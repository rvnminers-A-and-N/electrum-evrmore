"""assets_v2 in the Evrmore wallet: Q/R outputs, token-controlled addresses, regtest.

The scripts are those of a regtest node (assets_v2 branch) with the Evrmore marker.
"""
from electrum import constants
from electrum import evrmore
from electrum.assets import v2_asset_info, pull_meta_from_create_or_reissue_script, get_asset_vout_type
from electrum.transaction import (get_assets_from_script, get_address_from_output_script,
                                  is_asset_output_script_malformed_or_non_standard)

from . import ElectrumTestCase


def evr(h):
    return bytes.fromhex(h.replace('72766e', '657672'))  # 'rvn' -> 'evr', same length


ISSUE_V2 = evr("76a9143895cb1ff12f1305c80a220ca58ad3ff37b3683088acc04c5872766e51021f0441434d4500e87648170000000212205998d73f0b4dc8e2ba6ec706513a3f0d9fdfbca239906e50e39ba22295f892891220edae366d477aa9b46de5b292ab1711fca49a1b3813b5b68a35338335c4b95d3675")
UPDATE_META = evr("76a91468528c26c05cb33070d98acdff06772b733a32ec88acc03772766e5202020f0441434d450000000000000000ff1220d2dbd791842433201e5e5697092ff1e4c67ae4032d85c8c46bc2e868117909f375")
REMINT = evr("76a9148778df578f9a21ec986d726575d86745780c631b88acc01572766e520203070441434d450084d71700000000ff75")
TO_P2AH = evr("76a9147330f8b5ef077d8a3b16c0c62f5b531c5c9bab568777c01172766e740441434d45005ed0b20000000075")
TO_P2SH = evr("a91460cdec2a9c3f128a763b7d412d08a3fc8075b8ef87c01172766e740441434d45009435770000000075")
H160 = bytes.fromhex('7330f8b5ef077d8a3b16c0c62f5b531c5c9bab56')


class TestAssetsV2Evrmore(ElectrumTestCase):

    def setUp(self):
        super().setUp()
        constants.set_regtest()

    def tearDown(self):
        constants.set_mainnet()
        super().tearDown()

    def test_issue_and_updates(self):
        self.assertEqual({'ACME': 100_000_000_000}, get_assets_from_script(ISSUE_V2))
        self.assertEqual({}, get_assets_from_script(UPDATE_META))  # amount 0: no units (F-6)
        self.assertEqual({'ACME': 4 * 10 ** 8}, get_assets_from_script(REMINT))
        self.assertFalse(is_asset_output_script_malformed_or_non_standard(ISSUE_V2))
        self.assertFalse(is_asset_output_script_malformed_or_non_standard(REMINT))
        m = pull_meta_from_create_or_reissue_script(ISSUE_V2)
        self.assertEqual(('ACME', 2, True, True, 'q'), (m['name'], m['divisions'], m['reissuable'], m['has_ipfs'], m['type']))
        self.assertTrue(m['v2']['remintable'])
        self.assertEqual('r', pull_meta_from_create_or_reissue_script(UPDATE_META)['type'])
        self.assertEqual('Creation', get_asset_vout_type(ISSUE_V2))
        self.assertEqual('Reissue', get_asset_vout_type(REMINT))
        self.assertIsNone(v2_asset_info(TO_P2AH))
        self.assertIsNone(v2_asset_info(ISSUE_V2.replace(b'evr', b'rvn')))  # the other chain's marker

    def test_token_controlled_address(self):
        addr = get_address_from_output_script(TO_P2AH)
        self.assertEqual('JV31iLCdENoxt4WaEX8NYhiwYQGUSmsDE9', addr)  # version 43 on test/regtest
        self.assertTrue(evrmore.is_p2ah_address(addr))
        self.assertEqual(TO_P2AH[:25].hex(), evrmore.address_to_script(addr))
        self.assertEqual({'ACME': 30 * 10 ** 8}, get_assets_from_script(TO_P2AH))
        self.assertEqual({'ACME': 20 * 10 ** 8}, get_assets_from_script(TO_P2SH))
        main = evrmore.hash160_to_p2ah(H160, net=constants.EvrmoreMainnet)
        self.assertEqual('ASGx2AEs2mYSXPiqk8TzrCHCxK7cBcQ5pp', main)  # version 23, as the server computes
        self.assertTrue(evrmore.is_address(main, net=constants.EvrmoreMainnet))
        self.assertFalse(evrmore.is_address(main))


class TestRegistrationSource(ElectrumTestCase):
    # The OP_RETURN of `issuemineable &GOLD 100000000000 10 5` on a regtest node (units 0, no hash).
    MNBL = bytes.fromhex('6a274d4e424c010000e876481700000000ca9a3b0000000000c2eb0b000000000100000526474f4c44')

    def test_mineable_registration_is_a_metadata_source(self):
        from electrum.assets import registration_for_script, pull_meta_from_create_or_reissue_script
        self.assertEqual({'name': '&GOLD', 'units': 0, 'field': b'', 'kind': 'mineable'},
                         registration_for_script(self.MNBL))
        meta = pull_meta_from_create_or_reissue_script(self.MNBL)
        self.assertEqual(('&GOLD', 0, 0, False, False, 'm'),
                         (meta['name'], meta['sats_in_circulation'], meta['divisions'],
                          meta['reissuable'], meta['has_ipfs'], meta['type']))
        self.assertIsNone(registration_for_script(bytes.fromhex('6a0474657374')))
