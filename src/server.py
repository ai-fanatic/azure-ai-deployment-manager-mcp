"""
Azure AI Model Deployment Manager MCP Server
Implements the Model Context Protocol for Azure AI Foundry model deployments.
"""

import json
import logging
import sys
from typing import Any, Optional
from datetime import datetime
from enum import Enum

from tools import (
    DeploymentManager,
    DeploymentStatus,
    EndpointHealthStatus,
    CapabilityAggregator,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class MCPServer:
    """Model Context Protocol Server for Azure AI Deployments"""

    def __init__(self):
        """Initialize the MCP server"""
        self.deployment_manager = DeploymentManager()
        self.capability_aggregator = CapabilityAggregator()
        self.tools = self._define_tools()

    def _define_tools(self) -> list[dict]:
        """Define all available MCP tools"""
        return [
            {
                "name": "deploy_model",
                "description": "Deploy an AI model to Azure AI Foundry",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "subscription_id": {
                            "type": "string",
                            "description": "Azure subscription ID",
                        },
                        "resource_group": {
                            "type": "string",
                            "description": "Azure resource group name",
                        },
                        "project_name": {
                            "type": "string",
                            "description": "Azure AI project name",
                        },
                        "model_name": {
                            "type": "string",
                            "description": "Name of the model to deploy",
                        },
                        "deployment_name": {
                            "type": "string",
                            "description": "Name for the deployment",
                        },
                        "model_version": {
                            "type": "string",
                            "description": "Model version to deploy",
                        },
                        "sku_name": {
                            "type": "string",
                            "description": "SKU for the deployment (e.g., Standard_DS2_v2)",
                        },
                        "instance_count": {
                            "type": "integer",
                            "description": "Number of instances to deploy",
                            "default": 1,
                        },
                    },
                    "required": [
                        "subscription_id",
                        "resource_group",
                        "project_name",
                        "model_name",
                        "deployment_name",
                        "model_version",
                        "sku_name",
                    ],
                },
            },
            {
                "name": "list_deployments",
                "description": "List all model deployments across resource groups",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "subscription_id": {
                            "type": "string",
                            "description": "Azure subscription ID",
                        },
                        "resource_group": {
                            "type": "string",
                            "description": "Optional: Filter by resource group",
                        },
                        "project_name": {
                            "type": "string",
                            "description": "Optional: Filter by project name",
                        },
                        "status_filter": {
                            "type": "string",
                            "enum": ["Running", "Stopped", "Failed", "All"],
                            "description": "Filter by deployment status",
                        },
                    },
                    "required": ["subscription_id"],
                },
            },
            {
                "name": "check_endpoint",
                "description": "Check health and status of an endpoint",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "subscription_id": {
                            "type": "string",
                            "description": "Azure subscription ID",
                        },
                        "resource_group": {
                            "type": "string",
                            "description": "Resource group name",
                        },
                        "endpoint_name": {
                            "type": "string",
                            "description": "Name of the endpoint to check",
                        },
                        "include_metrics": {
                            "type": "boolean",
                            "description": "Include performance metrics in response",
                            "default": True,
                        },
                    },
                    "required": ["subscription_id", "resource_group", "endpoint_name"],
                },
            },
            {
                "name": "monitor_capabilities",
                "description": "Aggregate and monitor capabilities across resources",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "subscription_id": {
                            "type": "string",
                            "description": "Azure subscription ID",
                        },
                        "resource_groups": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of resource groups to monitor",
                        },
                        "capability_filter": {
                            "type": "string",
                            "description": "Optional: Filter by specific capability",
                        },
                    },
                    "required": ["subscription_id", "resource_groups"],
                },
            },
            {
                "name": "delete_deployment",
                "description": "Delete a model deployment with audit trail",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "subscription_id": {
                            "type": "string",
                            "description": "Azure subscription ID",
                        },
                        "resource_group": {
                            "type": "string",
                            "description": "Resource group name",
                        },
                        "project_name": {
                            "type": "string",
                            "description": "Project name",
                        },
                        "deployment_name": {
                            "type": "string",
                            "description": "Name of the deployment to delete",
                        },
                        "reason": {
                            "type": "string",
                            "description": "Reason for deletion (for audit trail)",
                        },
                    },
                    "required": [
                        "subscription_id",
                        "resource_group",
                        "project_name",
                        "deployment_name",
                    ],
                },
            },
        ]

    async def handle_tool_call(
        self, tool_name: str, tool_input: dict[str, Any]
    ) -> dict[str, Any]:
        """Handle tool calls from MCP client"""
        logger.info(f"Handling tool call: {tool_name} with input: {tool_input}")

        try:
            if tool_name == "deploy_model":
                return await self._deploy_model(tool_input)
            elif tool_name == "list_deployments":
                return await self._list_deployments(tool_input)
            elif tool_name == "check_endpoint":
                return await self._check_endpoint(tool_input)
            elif tool_name == "monitor_capabilities":
                return await self._monitor_capabilities(tool_input)
            elif tool_name == "delete_deployment":
                return await self._delete_deployment(tool_input)
            else:
                return {
                    "error": f"Unknown tool: {tool_name}",
                    "status": "error",
                }
        except Exception as e:
            logger.error(f"Error handling tool call: {str(e)}", exc_info=True)
            return {
                "error": str(e),
                "status": "error",
            }

    async def _deploy_model(self, params: dict[str, Any]) -> dict[str, Any]:
        """Deploy a model to Azure AI Foundry"""
        logger.info(f"Deploying model with params: {params}")

        try:
            deployment = self.deployment_manager.deploy_model(
                subscription_id=params["subscription_id"],
                resource_group=params["resource_group"],
                project_name=params["project_name"],
                model_name=params["model_name"],
                deployment_name=params["deployment_name"],
                model_version=params["model_version"],
                sku_name=params["sku_name"],
                instance_count=params.get("instance_count", 1),
            )

            return {
                "status": "success",
                "deployment": {
                    "id": deployment.get("id"),
                    "name": deployment.get("name"),
                    "status": deployment.get("status"),
                    "endpoint": deployment.get("endpoint"),
                    "created_at": deployment.get("created_at"),
                    "model": deployment.get("model"),
                },
                "message": f"Model {params['model_name']} deployed successfully as {params['deployment_name']}",
            }
        except Exception as e:
            logger.error(f"Deployment failed: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "deployment_name": params.get("deployment_name"),
            }

    async def _list_deployments(self, params: dict[str, Any]) -> dict[str, Any]:
        """List all deployments"""
        logger.info(f"Listing deployments with params: {params}")

        try:
            deployments = self.deployment_manager.list_deployments(
                subscription_id=params["subscription_id"],
                resource_group=params.get("resource_group"),
                project_name=params.get("project_name"),
                status_filter=params.get("status_filter", "All"),
            )

            return {
                "status": "success",
                "deployments": deployments,
                "count": len(deployments),
                "filters_applied": {
                    "resource_group": params.get("resource_group"),
                    "project_name": params.get("project_name"),
                    "status": params.get("status_filter", "All"),
                },
            }
        except Exception as e:
            logger.error(f"Failed to list deployments: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
            }

    async def _check_endpoint(self, params: dict[str, Any]) -> dict[str, Any]:
        """Check endpoint health"""
        logger.info(f"Checking endpoint with params: {params}")

        try:
            health = self.deployment_manager.check_endpoint_health(
                subscription_id=params["subscription_id"],
                resource_group=params["resource_group"],
                endpoint_name=params["endpoint_name"],
            )

            result = {
                "status": "success",
                "endpoint": params["endpoint_name"],
                "health_status": health.get("status"),
                "checked_at": datetime.utcnow().isoformat(),
                "details": {
                    "response_time_ms": health.get("response_time_ms"),
                    "availability": health.get("availability"),
                    "last_updated": health.get("last_updated"),
                },
            }

            if params.get("include_metrics", True):
                result["metrics"] = health.get("metrics", {})

            return result
        except Exception as e:
            logger.error(f"Failed to check endpoint: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "endpoint": params.get("endpoint_name"),
            }

    async def _monitor_capabilities(self, params: dict[str, Any]) -> dict[str, Any]:
        """Monitor capabilities across resources"""
        logger.info(f"Monitoring capabilities with params: {params}")

        try:
            capabilities = self.capability_aggregator.aggregate_capabilities(
                subscription_id=params["subscription_id"],
                resource_groups=params["resource_groups"],
                capability_filter=params.get("capability_filter"),
            )

            return {
                "status": "success",
                "aggregated_capabilities": capabilities,
                "resource_groups_scanned": params["resource_groups"],
                "scanned_at": datetime.utcnow().isoformat(),
                "summary": {
                    "total_capabilities": sum(
                        len(v) for v in capabilities.values() if isinstance(v, list)
                    ),
                    "filter_applied": params.get("capability_filter"),
                },
            }
        except Exception as e:
            logger.error(f"Failed to monitor capabilities: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
            }

    async def _delete_deployment(self, params: dict[str, Any]) -> dict[str, Any]:
        """Delete a deployment with audit trail"""
        logger.info(f"Deleting deployment with params: {params}")

        try:
            audit_record = self.deployment_manager.delete_deployment(
                subscription_id=params["subscription_id"],
                resource_group=params["resource_group"],
                project_name=params["project_name"],
                deployment_name=params["deployment_name"],
                reason=params.get("reason", "No reason provided"),
            )

            return {
                "status": "success",
                "message": f"Deployment {params['deployment_name']} deleted successfully",
                "deployment_name": params["deployment_name"],
                "audit_trail": {
                    "deleted_at": audit_record.get("deleted_at"),
                    "deleted_by": audit_record.get("deleted_by"),
                    "reason": audit_record.get("reason"),
                    "audit_id": audit_record.get("audit_id"),
                },
            }
        except Exception as e:
            logger.error(f"Failed to delete deployment: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "deployment_name": params.get("deployment_name"),
            }

    def get_tools(self) -> list[dict]:
        """Return list of available tools"""
        return self.tools


async def main():
    """Main entry point"""
    logger.info("Starting Azure AI Model Deployment Manager MCP Server")
    server = MCPServer()
    
    # Output tools in JSON format for MCP protocol
    print(json.dumps({"tools": server.get_tools()}))
    logger.info("MCP Server initialized with 5 tools")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
