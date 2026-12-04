# -*- coding: utf-8 -*-
#
# Electrum - lightweight Bitcoin client
# Copyright (C) 2018 The Electrum developers
#
# Permission is hereby granted, free of charge, to any person
# obtaining a copy of this software and associated documentation files
# (the "Software"), to deal in the Software without restriction,
# including without limitation the rights to use, copy, modify, merge,
# publish, distribute, sublicense, and/or sell copies of the Software,
# and to permit persons to whom the Software is furnished to do so,
# subject to the following conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS
# BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
# ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
# CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import os
import json

from typing import NamedTuple, Union

# Can't import from util due to circular
def inv_dict(d):
    return {v: k for k, v in d.items()}

def read_json(filename, default):
    path = os.path.join(os.path.dirname(__file__), filename)
    try:
        with open(path, 'r') as f:
            r = json.loads(f.read())
    except:
        r = default
    return r


GIT_REPO_URL = "https://github.com/EvrmoreOrg/electrum-evrmore"
GIT_REPO_ISSUES_URL = "https://github.com/EvrmoreOrg/electrum-evrmore/issues"
BIP39_WALLET_FORMATS = read_json('bip39_wallet_formats.json', [])


class BurnAmounts(NamedTuple):
    IssueAssetBurnAmount: Union[int, float]
    ReissueAssetBurnAmount: Union[int, float]
    IssueSubAssetBurnAmount: Union[int, float]
    IssueUniqueAssetBurnAmount: Union[int, float]
    IssueMsgChannelAssetBurnAmount: Union[int, float]
    IssueQualifierAssetBurnAmount: Union[int, float]
    IssueSubQualifierAssetBurnAmount: Union[int, float]
    IssueRestrictedAssetBurnAmount: Union[int, float]
    AddNullQualifierTagBurnAmount: Union[int, float]


class BurnAddresses(NamedTuple):
    IssueAssetBurnAddress: str
    ReissueAssetBurnAddress: str
    IssueSubAssetBurnAddress: str
    IssueUniqueAssetBurnAddress: str
    IssueMsgChannelAssetBurnAddress: str
    IssueQualifierAssetBurnAddress: str
    IssueSubQualifierAssetBurnAddress: str
    IssueRestrictedAssetBurnAddress: str
    AddNullQualifierTagBurnAddress: str
    GlobalBurnAddress: str

class AbstractNet:
    GENESIS = None
    CHECKPOINTS = None
    DGW_CHECKPOINTS = None
    DGW_CHECKPOINTS_SPACING = 0
    DGW_CHECKPOINTS_START = 0
    MATURE = 0

    NET_NAME: str
    TESTNET: bool
    WIF_PREFIX: int
    ADDRTYPE_P2PKH: int
    ADDRTYPE_P2SH: int
    # Token-controlled addresses (assets_v2 P2AH outputs); None on a chain without them.
    ADDRTYPE_P2AH = None
    BURN_MINT_ADDRESS = None
    ISSUE_MINEABLE_BURN_ADDRESS = None  # &NAME registrations (mineable assets)
    ISSUE_VOTE_TOKEN_BURN_ADDRESS = None  # BASE^PART vote token registrations
    SEGWIT_HRP: str  # the Bech32m HRP of post-quantum (pq_v2, witness version 2) addresses
    BOLT11_HRP: str
    # First height under the pq_v2 deployment (feat/pq-outputs); None where it is not scheduled.
    PQ_V2_ACTIVATION_HEIGHT = None
    GENESIS: str
    BLOCK_HEIGHT_FIRST_LIGHTNING_CHANNELS: int = 0
    BIP44_COIN_TYPE: int
    LN_REALM_BYTE: int

    @classmethod
    def max_legacy_checkpoint(cls) -> int:
        return max(0, len(cls.CHECKPOINTS) * 2016 - 1)

    @classmethod
    def max_checkpoint(cls) -> int:
        # DGW Checkpoints start at height 400,000 and are every 2016 blocks after
        return max(0, cls.DGW_CHECKPOINTS_START + (len(cls.DGW_CHECKPOINTS) * cls.DGW_CHECKPOINTS_SPACING) - 1)

    @classmethod
    def in_dgw_checkpoint_region(cls, height: int) -> bool:
        '''True inside the DGW checkpoints (headers come in 2016-header chunks there).
        A net without DGW checkpoints (regtest) has no such region.'''
        return bool(cls.DGW_CHECKPOINTS) and cls.DGW_CHECKPOINTS_START <= height <= cls.max_checkpoint()

    @classmethod
    def rev_genesis_bytes(cls) -> bytes:
        from . import bitcoin
        return bytes.fromhex(bitcoin.rev_hex(cls.GENESIS))


def _dgw_checkpoints(filename):
    # One entry per 2016-header chunk, [[first hash, target], [last hash, target]]. electrum-evrmore
    # (4.3 line) trusted the files only up to the first header of their last entry; the last
    # entry is left out here, which keeps that boundary with this code's arithmetic.
    return read_json(filename, [])[:-1]


class EvrmoreMainnet(AbstractNet):
    NET_NAME = "mainnet"
    TESTNET = False
    WIF_PREFIX = 128
    ADDRTYPE_P2PKH = 33
    ADDRTYPE_P2SH = 92
    ADDRTYPE_P2SH_ALT = 92
    ADDRTYPE_P2AH = 23
    BURN_MINT_ADDRESS = 'EXBurnMintXXXXXXXXXXXXXXXXXXXbdK5E'
    ISSUE_MINEABLE_BURN_ADDRESS = 'EXissueMineabLeAssetXXXXXXXXYFtQxy'
    ISSUE_VOTE_TOKEN_BURN_ADDRESS = 'EXissueVoteTokenXXXXXXXXXXXXVythgd'
    MATURE = 60
    SEGWIT_HRP = "evr"
    BOLT11_HRP = "ec"
    GENESIS = "0000007b11d0481b2420a7c656ef76775d54ab5b29ee7ea250bc768535693b05"
    DEFAULT_PORTS = {'t': '50001', 's': '50002'}
    DEFAULT_SERVERS = read_json('servers.json', {})
    CHECKPOINTS = []
    DGW_CHECKPOINTS = _dgw_checkpoints('checkpoints_dgw_mainnet.json')
    DGW_CHECKPOINTS_SPACING = 2016
    DGW_CHECKPOINTS_START = 0  # DGW from block 0

    # EvrProgPow from the first block (1 s before the genesis timestamp).
    EvrhashActivationTS = 1667072172 - 1
    EvrhashActivationHeight = 0
    nDGWActivationBlock = 0

    DEFAULT_MESSAGE_CHANNELS = []
    ASSET_PREFIX = b'evr'
    SHORT_NAME = 'EVR'
    LONG_NAME = 'Evrmore'

    MULTISIG_ASSETS = False

    XPRV_HEADERS = {
        'standard': 0x0488ade4,  # xprv
        'p2wpkh-p2sh': 0x049d7878,  # yprv
        'p2wsh-p2sh': 0x0295b005,  # Yprv
        'p2wpkh': 0x04b2430c,  # zprv
        'p2wsh': 0x02aa7a99,  # Zprv
    }
    XPRV_HEADERS_INV = inv_dict(XPRV_HEADERS)
    XPUB_HEADERS = {
        'standard': 0x0488b21e,  # xpub
        'p2wpkh-p2sh': 0x049d7cb2,  # ypub
        'p2wsh-p2sh': 0x0295b43f,  # Ypub
        'p2wpkh': 0x04b24746,  # zpub
        'p2wsh': 0x02aa7ed3,  # Zpub
    }
    XPUB_HEADERS_INV = inv_dict(XPUB_HEADERS)
    BIP44_COIN_TYPE = 175

    BURN_AMOUNTS = BurnAmounts(
        IssueAssetBurnAmount=500,
        ReissueAssetBurnAmount=100,
        IssueSubAssetBurnAmount=100,
        IssueUniqueAssetBurnAmount=5,
        IssueMsgChannelAssetBurnAmount=100,
        IssueQualifierAssetBurnAmount=1000,
        IssueSubQualifierAssetBurnAmount=100,
        IssueRestrictedAssetBurnAmount=1500,
        AddNullQualifierTagBurnAmount=0.1
    )

    BURN_ADDRESSES = BurnAddresses(
        IssueAssetBurnAddress='EXissueAssetXXXXXXXXXXXXXXXXYiYRBD',
        ReissueAssetBurnAddress='EXReissueAssetXXXXXXXXXXXXXXY1ANQH',
        IssueSubAssetBurnAddress='EXissueSubAssetXXXXXXXXXXXXXWW1ASo',
        IssueUniqueAssetBurnAddress='EXissueUniqueAssetXXXXXXXXXXTZjZJ5',
        IssueMsgChannelAssetBurnAddress='EXissueMsgChanneLAssetXXXXXXXD3mRa',
        IssueQualifierAssetBurnAddress='EXissueQuaLifierXXXXXXXXXXXXW5Zxyf',
        IssueSubQualifierAssetBurnAddress='EXissueSubQuaLifierXXXXXXXXXUgTjtu',
        IssueRestrictedAssetBurnAddress='EXissueRestrictedXXXXXXXXXXXZZMynb',
        AddNullQualifierTagBurnAddress='EXaddTagBurnXXXXXXXXXXXXXXXXb5HLXh',
        GlobalBurnAddress='EXBurnXXXXXXXXXXXXXXXXXXXXXXZ8ZjfN'
    )


class EvrmoreTestnet(AbstractNet):
    NET_NAME = "testnet"
    BIP44_COIN_TYPE = 1
    LN_REALM_BYTE = 0
    LN_DNS_SEEDS = [
    ]
    TESTNET = True
    WIF_PREFIX = 239
    ADDRTYPE_P2PKH = 111
    ADDRTYPE_P2SH = 196
    ADDRTYPE_P2SH_ALT = 196
    ADDRTYPE_P2AH = 43
    BURN_MINT_ADDRESS = 'n1BurnMintXXXXXXXXXXXXXXXXXXbVTQiY'
    ISSUE_MINEABLE_BURN_ADDRESS = 'n1issueMineabLeAssetXXXXXXXXYecPzM'
    ISSUE_VOTE_TOKEN_BURN_ADDRESS = 'n1issueVoteTokenXXXXXXXXXXXXXYLbuR'
    MATURE = 60
    SEGWIT_HRP = "tevr"
    BOLT11_HRP = "tc"
    GENESIS = "00000044bc03f8460e64bc07b080f4929b1cb96fda46b8bd806e57bfb9db82f4"
    DEFAULT_PORTS = {'t': '51001', 's': '51002'}
    DEFAULT_SERVERS = read_json('servers_testnet.json', {})
    CHECKPOINTS = []
    DGW_CHECKPOINTS = _dgw_checkpoints('checkpoints_dgw_testnet.json')
    DGW_CHECKPOINTS_SPACING = 2016
    DGW_CHECKPOINTS_START = 0

    # Test net headers are SHA256d (80 bytes); EvrProgPow is scheduled for 2050.
    EvrhashActivationTS = 2524629600
    EvrhashActivationHeight = 14289094
    nDGWActivationBlock = 0

    DEFAULT_MESSAGE_CHANNELS = []
    ASSET_PREFIX = b'evr'
    SHORT_NAME = 'tEVR'
    LONG_NAME = 'Evrmore'
    MULTISIG_ASSETS = False

    XPRV_HEADERS = {
        'standard': 0x04358394,  # tprv
        'p2wpkh-p2sh': 0x044a4e28,  # uprv
        'p2wsh-p2sh': 0x024285b5,  # Uprv
        'p2wpkh': 0x045f18bc,  # vprv
        'p2wsh': 0x02575048,  # Vprv
    }
    XPRV_HEADERS_INV = inv_dict(XPRV_HEADERS)
    XPUB_HEADERS = {
        'standard': 0x043587cf,  # tpub
        'p2wpkh-p2sh': 0x044a5262,  # upub
        'p2wsh-p2sh': 0x024289ef,  # Upub
        'p2wpkh': 0x045f1cf6,  # vpub
        'p2wsh': 0x02575483,  # Vpub
    }
    XPUB_HEADERS_INV = inv_dict(XPUB_HEADERS)

    BURN_AMOUNTS = BurnAmounts(
        IssueAssetBurnAmount=500,
        ReissueAssetBurnAmount=100,
        IssueSubAssetBurnAmount=100,
        IssueUniqueAssetBurnAmount=5,
        IssueMsgChannelAssetBurnAmount=100,
        IssueQualifierAssetBurnAmount=1000,
        IssueSubQualifierAssetBurnAmount=100,
        IssueRestrictedAssetBurnAmount=1500,
        AddNullQualifierTagBurnAmount=0.1
    )

    BURN_ADDRESSES = BurnAddresses(
        IssueAssetBurnAddress='n1issueAssetXXXXXXXXXXXXXXXXWdnemQ',
        ReissueAssetBurnAddress='n1ReissueAssetXXXXXXXXXXXXXXWG9NLd',
        IssueSubAssetBurnAddress='n1issueSubAssetXXXXXXXXXXXXXbNiH6v',
        IssueUniqueAssetBurnAddress='n1issueUniqueAssetXXXXXXXXXXS4695i',
        IssueMsgChannelAssetBurnAddress='n1issueMsgChanneLAssetXXXXXXT2PBdD',
        IssueQualifierAssetBurnAddress='n1issueQuaLifierXXXXXXXXXXXXUysLTj',
        IssueSubQualifierAssetBurnAddress='n1issueSubQuaLifierXXXXXXXXXYffPLh',
        IssueRestrictedAssetBurnAddress='n1issueRestrictedXXXXXXXXXXXXZVT9V',
        AddNullQualifierTagBurnAddress='n1addTagBurnXXXXXXXXXXXXXXXXX5oLMH',
        GlobalBurnAddress='n1BurnXXXXXXXXXXXXXXXXXXXXXXU1qejP'
    )


class EvrmoreRegtest(EvrmoreTestnet):
    """Local regression-test chain (SHA256d, 80-byte headers): loopback servers only."""
    NET_NAME = "regtest"
    GENESIS = "5177b521d358ee45b83abbe2597a01511846c1bb3c08c14dc762a4649a7d2fc9"
    DEFAULT_PORTS = {'t': '50201', 's': '50202'}
    DEFAULT_SERVERS = {}
    CHECKPOINTS = []
    DGW_CHECKPOINTS = []
    MATURE = 100
    SHORT_NAME = 'rEVR'
    SEGWIT_HRP = "ecrt"
    # regtest: pq_v2 start 0, window 144, threshold 108, so active from height 432 (pq-outputs.md 6)
    PQ_V2_ACTIVATION_HEIGHT = 432


class EvrmoreDevnet(EvrmoreTestnet):
    """Development chain (feat/devnet, CDevNetParams): SHA256d proof of work with 80-byte headers,
    DGW from the first block, every deployment active from genesis."""
    NET_NAME = "devnet"
    GENESIS = "0000215c7586b38ea18a559a3e7e7f237c02a982e30d29abbf340e78efb3ee0f"
    DEFAULT_PORTS = {'t': '50031', 's': '50032'}
    DEFAULT_SERVERS = {}
    CHECKPOINTS = []
    DGW_CHECKPOINTS = []
    WIF_PREFIX = 232
    ADDRTYPE_P2PKH = 132
    ADDRTYPE_P2SH = 135
    ADDRTYPE_P2SH_ALT = 135
    ADDRTYPE_P2AH = 100
    SEGWIT_HRP = "edev"
    MATURE = 100
    # SHA256d headers for good: EvrProgPow never starts on the development chain
    EvrhashActivationTS = 0xffffffff
    EvrhashActivationHeight = 2 ** 31 - 1
    nDGWActivationBlock = 0
    PQ_V2_ACTIVATION_HEIGHT = 0
    SHORT_NAME = 'dEVR'
    XPRV_HEADERS = {'standard': 0x030E7E0A}  # edrv
    XPRV_HEADERS_INV = inv_dict(XPRV_HEADERS)
    XPUB_HEADERS = {'standard': 0x030E8245}  # edub
    XPUB_HEADERS_INV = inv_dict(XPUB_HEADERS)
    BURN_MINT_ADDRESS = 'vEBurnMintXXXXXXXXXXXXXXXXXXXSiN4H'
    ISSUE_MINEABLE_BURN_ADDRESS = 'vEissueMineabLeAssetXXXXXXXXZJMn8g'
    ISSUE_VOTE_TOKEN_BURN_ADDRESS = 'vEissueVoteTokenXXXXXXXXXXXXU912uH'
    BURN_ADDRESSES = BurnAddresses(
        IssueAssetBurnAddress='vEissueAssetXXXXXXXXXXXXXXXXZt1TKa',
        ReissueAssetBurnAddress='vEReissueAssetXXXXXXXXXXXXXXWCBKyR',
        IssueSubAssetBurnAddress='vEissueSubAssetXXXXXXXXXXXXXXyq78q',
        IssueUniqueAssetBurnAddress='vEissueUniqueAssetXXXXXXXXXXVUTkea',
        IssueMsgChannelAssetBurnAddress='vEissueMsgChanneLAssetXXXXXXUAwhs2',
        IssueQualifierAssetBurnAddress='vEissueQuaLifierXXXXXXXXXXXXUE9Wur',
        IssueSubQualifierAssetBurnAddress='vEissueSubQuaLifierXXXXXXXXXXMQETW',
        IssueRestrictedAssetBurnAddress='vEissueRestrictedXXXXXXXXXXXcg3XfK',
        AddNullQualifierTagBurnAddress='vEaddTagBurnXXXXXXXXXXXXXXXXbCtYkC',
        GlobalBurnAddress='vEBurnXXXXXXXXXXXXXXXXXXXXXXW3pEUF'
    )


def all_subclasses(cls):
    """Return all (transitive) subclasses of cls."""
    res = set(cls.__subclasses__())
    for sub in res.copy():
        res |= all_subclasses(sub)
    return res

NETS_LIST = tuple(all_subclasses(AbstractNet))

# don't import net directly, import the module instead (so that net is singleton)
net = EvrmoreMainnet


def set_mainnet():
    global net
    net = EvrmoreMainnet

def set_testnet():
    global net
    net = EvrmoreTestnet

def set_regtest():
    global net
    net = EvrmoreRegtest

def set_devnet():
    global net
    net = EvrmoreDevnet
