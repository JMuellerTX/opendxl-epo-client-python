from dxlbootstrap.util import MessageUtils
from dxlepoclient import EpoClient, OutputFormat
from tests.test_base import BaseClientTest
from tests.test_value_constants import *
from tests.mock_eposerver import MockEpoServer


class TestClient(BaseClientTest):

    def test_init_valid_unique_id(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            for use_commands_service in [True, False]:
                with MockEpoServer(dxl_client,
                                   use_commands_service=use_commands_service):
                    epo_id = LOCAL_TEST_SERVER_NAME +\
                             str(DEFAULT_EPO_SERVER_ID)
                    epo_client = EpoClient(dxl_client, epo_unique_id=epo_id)
                    self.assertEqual(epo_client._epo_unique_id, epo_id)
                    self.assertIn("core.help", epo_client.help())

    def test_init_valid_remote_unique_id_and_unauthorized_command_service(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            with MockEpoServer(dxl_client,
                               use_commands_service=True,
                               id_number="0",
                               user_authorized=False),\
                    MockEpoServer(dxl_client,
                                  use_commands_service=False,
                                  id_number=1):
                epo_id = LOCAL_TEST_SERVER_NAME + "1"
                epo_client = EpoClient(dxl_client,
                                       epo_unique_id=epo_id)
                self.assertEqual(epo_client._epo_unique_id, epo_id)
                self.assertIn("core.help", epo_client.help())

    def test_init_invalid_unique_id(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            for use_commands_service in [True, False]:
                with MockEpoServer(dxl_client,
                                   use_commands_service=use_commands_service):
                    epo_id = LOCAL_TEST_SERVER_NAME + "1"
                    self.assertRaisesRegex(
                        Exception,
                        "No ePO DXL services are registered " +
                        "with the DXL fabric for id: " + epo_id,
                        EpoClient,
                        dxl_client,
                        epo_unique_id=epo_id
                    )

    def test_init_no_unique_id_and_no_epo_service(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            self.assertRaisesRegex(
                Exception,
                "No ePO DXL services are registered with the DXL fabric",
                EpoClient,
                dxl_client)

    def test_init_no_unique_id_and_one_epo_service(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            for use_commands_service in [True, False]:
                with MockEpoServer(dxl_client,
                                   use_commands_service=use_commands_service):
                    epo_client = EpoClient(dxl_client)
                    self.assertEqual(epo_client._epo_unique_id,
                                     LOCAL_TEST_SERVER_NAME +
                                     str(DEFAULT_EPO_SERVER_ID))
                    self.assertIn("core.help", epo_client.help())

    def test_init_no_unique_id_and_multiple_epo_services(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            for use_commands_service in [True, False]:
                with MockEpoServer(dxl_client, id_number=0,
                                   use_commands_service=use_commands_service), \
                     MockEpoServer(dxl_client, id_number=1,
                                   use_commands_service=use_commands_service):
                    self.assertRaisesRegex(
                        Exception,
                        "Multiple ePO DXL services are registered.*" +
                        LOCAL_TEST_SERVER_NAME + '0' + ", " +
                        LOCAL_TEST_SERVER_NAME + '1',
                        EpoClient,
                        dxl_client)

    def test_init_no_unique_id_with_both_remote_and_command_services(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            with MockEpoServer(dxl_client, id_number=0,
                               use_commands_service=True), \
                    MockEpoServer(dxl_client, id_number=1,
                                  use_commands_service=False):
                self.assertRaisesRegex(
                    Exception,
                    "Multiple ePO DXL services are registered.*" +
                    LOCAL_TEST_SERVER_NAME + '0' + ", " +
                    LOCAL_TEST_SERVER_NAME + '1',
                    EpoClient,
                    dxl_client)

    def test_init_same_unique_id_remote_preferred_to_commands_service(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            with MockEpoServer(dxl_client, use_commands_service=True,
                               user_authorized=False), \
                     MockEpoServer(dxl_client,
                                   use_commands_service=False):
                epo_client = EpoClient(dxl_client)
                self.assertEqual(epo_client._epo_unique_id,
                                 LOCAL_TEST_SERVER_NAME +
                                 str(DEFAULT_EPO_SERVER_ID))
                self.assertIn("core.help", epo_client.help())

    def test_lookup_epo_unique_identifiers(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            for use_commands_service in [True, False]:
                with MockEpoServer(dxl_client,
                                   use_commands_service=use_commands_service):
                    epo_ids = EpoClient.lookup_epo_unique_identifiers(
                        dxl_client)
                    self.assertEqual(
                        {LOCAL_TEST_SERVER_NAME + str(DEFAULT_EPO_SERVER_ID)},
                        epo_ids)

    def test_help(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            for use_commands_service in [True, False]:
                with MockEpoServer(dxl_client,
                                   use_commands_service=use_commands_service):
                    epo_client = EpoClient(
                        dxl_client,
                        epo_unique_id=LOCAL_TEST_SERVER_NAME + str(
                            DEFAULT_EPO_SERVER_ID)
                    )

                    # Run it twice to validate the command vs. remote
                    # service failover logic for request topics
                    for _ in range(2):
                        result = epo_client.help()

                        self.assertEqual(result, HELP_CMD_RESPONSE_PAYLOAD)

    def test_run_command(self):
        with self.create_client(max_retries=0) as dxl_client:
            dxl_client.connect()

            for use_commands_service in [True, False]:
                with MockEpoServer(dxl_client,
                                   use_commands_service=use_commands_service):
                    epo_client = EpoClient(
                        dxl_client,
                        epo_unique_id=LOCAL_TEST_SERVER_NAME + str(
                            DEFAULT_EPO_SERVER_ID)
                    )

                    # Run it twice to validate the command vs. remote
                    # service failover logic for request topics
                    for _ in range(2):
                        res = epo_client.run_command(
                            "system.find",
                            {"searchText": SYSTEM_FIND_OSTYPE_LINUX},
                            output_format=OutputFormat.JSON
                        )

                        res_list = MessageUtils.json_to_dict(res)

                        self.assertEqual(res_list, SYSTEM_FIND_PAYLOAD)

    def test_run_command_rejects_invalid_command_name(self):
        client = EpoClient.__new__(EpoClient)
        client._use_epo_commands_service = True
        client._epo_unique_id = "epo1"
        for bad_cmd in ("", "system/find", "system.#", "system.+", "system.find\0"):
            with self.assertRaises(ValueError):
                client.run_command(bad_cmd)

    def test_query_service_registry_handles_non_dict_response(self):
        from dxlclient.message import Response

        class FakeDxlClient(object):
            def __init__(self, payload):
                self._payload = payload

            def sync_request(self, request, timeout=None):  # pylint: disable=unused-argument
                resp = Response(request)
                resp.payload = self._payload
                return resp

        for payload in (b"[]", b'{"services": null}', b'{"services": []}'):
            result = EpoClient._query_service_registry(
                FakeDxlClient(payload), 5, EpoClient.DXL_SERVICE_TYPE
            )
            self.assertEqual(list(result), [])
        with self.assertRaises(ValueError):
            EpoClient._query_service_registry(
                FakeDxlClient(b"null"), 5, EpoClient.DXL_SERVICE_TYPE
            )

