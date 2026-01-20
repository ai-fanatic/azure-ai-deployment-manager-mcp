"""
Unit tests for Azure AI MCP Server
"""

import unittest
import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from server import MCPServer


class TestMCPServer(unittest.TestCase):
    """Test cases for MCP Server"""

    def setUp(self):
        """Set up test fixtures"""
        self.server = MCPServer()

    def test_server_initialization(self):
        """Test server initializes correctly"""
        self.assertIsNotNone(self.server)
        self.assertIsNotNone(self.server.deployment_manager)
        self.assertIsNotNone(self.server.capability_aggregator)

    def test_tools_defined(self):
        """Test all tools are defined"""
        tools = self.server.get_tools()
        self.assertEqual(len(tools), 5)

        tool_names = [t["name"] for t in tools]
        self.assertIn("deploy_model", tool_names)
        self.assertIn("list_deployments", tool_names)
        self.assertIn("check_endpoint", tool_names)
        self.assertIn("monitor_capabilities", tool_names)
        self.assertIn("delete_deployment", tool_names)

    def test_deploy_model_tool_schema(self):
        """Test deploy_model tool schema is valid"""
        tools = self.server.get_tools()
        deploy_tool = next(t for t in tools if t["name"] == "deploy_model")

        self.assertIn("description", deploy_tool)
        self.assertIn("inputSchema", deploy_tool)
        self.assertEqual(deploy_tool["inputSchema"]["type"], "object")
        self.assertIn("properties", deploy_tool["inputSchema"])
        self.assertIn("required", deploy_tool["inputSchema"])

    def test_list_deployments_tool_schema(self):
        """Test list_deployments tool schema is valid"""
        tools = self.server.get_tools()
        list_tool = next(t for t in tools if t["name"] == "list_deployments")

        self.assertIn("description", list_tool)
        self.assertIn("inputSchema", list_tool)
        self.assertEqual(list_tool["inputSchema"]["type"], "object")

    def test_check_endpoint_tool_schema(self):
        """Test check_endpoint tool schema is valid"""
        tools = self.server.get_tools()
        check_tool = next(t for t in tools if t["name"] == "check_endpoint")

        self.assertIn("description", check_tool)
        self.assertIn("inputSchema", check_tool)

    def test_monitor_capabilities_tool_schema(self):
        """Test monitor_capabilities tool schema is valid"""
        tools = self.server.get_tools()
        monitor_tool = next(t for t in tools if t["name"] == "monitor_capabilities")

        self.assertIn("description", monitor_tool)
        self.assertIn("inputSchema", monitor_tool)

    def test_delete_deployment_tool_schema(self):
        """Test delete_deployment tool schema is valid"""
        tools = self.server.get_tools()
        delete_tool = next(t for t in tools if t["name"] == "delete_deployment")

        self.assertIn("description", delete_tool)
        self.assertIn("inputSchema", delete_tool)

    def test_handle_deploy_model_tool_call(self):
        """Test handling deploy_model tool call"""
        async def run_test():
            result = await self.server.handle_tool_call(
                "deploy_model",
                {
                    "subscription_id": "test-sub",
                    "resource_group": "test-rg",
                    "project_name": "test-proj",
                    "model_name": "gpt-4",
                    "deployment_name": "test-dep",
                    "model_version": "2024-01-01",
                    "sku_name": "Standard_DS2_v2",
                },
            )

            self.assertEqual(result["status"], "success")
            self.assertIn("deployment", result)
            self.assertEqual(result["deployment"]["name"], "test-dep")
            return True

        loop = asyncio.get_event_loop()
        self.assertTrue(loop.run_until_complete(run_test()))

    def test_handle_list_deployments_tool_call(self):
        """Test handling list_deployments tool call"""
        async def run_test():
            # First deploy a model
            await self.server.handle_tool_call(
                "deploy_model",
                {
                    "subscription_id": "test-sub",
                    "resource_group": "test-rg",
                    "project_name": "test-proj",
                    "model_name": "gpt-4",
                    "deployment_name": "test-dep",
                    "model_version": "2024-01-01",
                    "sku_name": "Standard_DS2_v2",
                },
            )

            # Then list deployments
            result = await self.server.handle_tool_call(
                "list_deployments",
                {
                    "subscription_id": "test-sub",
                },
            )

            self.assertEqual(result["status"], "success")
            self.assertIn("deployments", result)
            self.assertGreater(result["count"], 0)
            return True

        loop = asyncio.get_event_loop()
        self.assertTrue(loop.run_until_complete(run_test()))

    def test_handle_check_endpoint_tool_call(self):
        """Test handling check_endpoint tool call"""
        async def run_test():
            # First deploy a model
            await self.server.handle_tool_call(
                "deploy_model",
                {
                    "subscription_id": "test-sub",
                    "resource_group": "test-rg",
                    "project_name": "test-proj",
                    "model_name": "gpt-4",
                    "deployment_name": "test-endpoint",
                    "model_version": "2024-01-01",
                    "sku_name": "Standard_DS2_v2",
                },
            )

            # Check endpoint health
            result = await self.server.handle_tool_call(
                "check_endpoint",
                {
                    "subscription_id": "test-sub",
                    "resource_group": "test-rg",
                    "endpoint_name": "test-endpoint",
                    "include_metrics": True,
                },
            )

            self.assertEqual(result["status"], "success")
            self.assertIn("health_status", result)
            self.assertIn("metrics", result)
            return True

        loop = asyncio.get_event_loop()
        self.assertTrue(loop.run_until_complete(run_test()))

    def test_handle_monitor_capabilities_tool_call(self):
        """Test handling monitor_capabilities tool call"""
        async def run_test():
            result = await self.server.handle_tool_call(
                "monitor_capabilities",
                {
                    "subscription_id": "test-sub",
                    "resource_groups": ["rg-1", "rg-2"],
                },
            )

            self.assertEqual(result["status"], "success")
            self.assertIn("aggregated_capabilities", result)
            self.assertEqual(len(result["resource_groups_scanned"]), 2)
            return True

        loop = asyncio.get_event_loop()
        self.assertTrue(loop.run_until_complete(run_test()))

    def test_handle_delete_deployment_tool_call(self):
        """Test handling delete_deployment tool call"""
        async def run_test():
            # First deploy a model
            await self.server.handle_tool_call(
                "deploy_model",
                {
                    "subscription_id": "test-sub",
                    "resource_group": "test-rg",
                    "project_name": "test-proj",
                    "model_name": "gpt-4",
                    "deployment_name": "test-delete",
                    "model_version": "2024-01-01",
                    "sku_name": "Standard_DS2_v2",
                },
            )

            # Delete the deployment
            result = await self.server.handle_tool_call(
                "delete_deployment",
                {
                    "subscription_id": "test-sub",
                    "resource_group": "test-rg",
                    "project_name": "test-proj",
                    "deployment_name": "test-delete",
                    "reason": "Testing deletion",
                },
            )

            self.assertEqual(result["status"], "success")
            self.assertIn("audit_trail", result)
            return True

        loop = asyncio.get_event_loop()
        self.assertTrue(loop.run_until_complete(run_test()))

    def test_handle_invalid_tool_call(self):
        """Test handling invalid tool call"""
        async def run_test():
            result = await self.server.handle_tool_call(
                "invalid_tool",
                {},
            )

            self.assertEqual(result["status"], "error")
            self.assertIn("error", result)
            return True

        loop = asyncio.get_event_loop()
        self.assertTrue(loop.run_until_complete(run_test()))


if __name__ == "__main__":
    unittest.main()
