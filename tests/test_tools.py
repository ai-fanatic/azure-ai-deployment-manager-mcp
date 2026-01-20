"""
Unit tests for Azure AI Deployment Manager tools
"""

import unittest
from datetime import datetime
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tools import (
    DeploymentManager,
    CapabilityAggregator,
    DeploymentStatus,
    EndpointHealthStatus,
)


class TestDeploymentManager(unittest.TestCase):
    """Test cases for DeploymentManager"""

    def setUp(self):
        """Set up test fixtures"""
        self.manager = DeploymentManager()
        self.subscription_id = "test-subscription-123"
        self.resource_group = "test-rg"
        self.project_name = "test-project"

    def test_deploy_model_success(self):
        """Test successful model deployment"""
        result = self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            model_name="gpt-4",
            deployment_name="test-deployment",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
            instance_count=2,
        )

        self.assertIsNotNone(result)
        self.assertEqual(result["name"], "test-deployment")
        self.assertEqual(result["model"], "gpt-4")
        self.assertEqual(result["version"], "2024-01-01")
        self.assertEqual(result["sku"], "Standard_DS2_v2")
        self.assertEqual(result["instance_count"], 2)
        self.assertEqual(result["status"], DeploymentStatus.RUNNING.value)
        self.assertIn("endpoint", result)
        self.assertIn("id", result)

    def test_deploy_model_creates_endpoint_url(self):
        """Test that deployment creates proper endpoint URL"""
        result = self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            model_name="gpt-4",
            deployment_name="my-deployment",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        self.assertTrue(result["endpoint"].startswith("https://"))
        self.assertIn("my-deployment", result["endpoint"])
        self.assertIn(self.resource_group, result["endpoint"])

    def test_list_deployments_all(self):
        """Test listing all deployments"""
        # Deploy multiple models
        self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            model_name="gpt-4",
            deployment_name="deployment-1",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            model_name="claude-3",
            deployment_name="deployment-2",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        deployments = self.manager.list_deployments(
            subscription_id=self.subscription_id
        )

        self.assertEqual(len(deployments), 2)

    def test_list_deployments_by_resource_group(self):
        """Test filtering deployments by resource group"""
        # Deploy to different resource groups
        self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group="rg-1",
            project_name=self.project_name,
            model_name="gpt-4",
            deployment_name="deployment-1",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group="rg-2",
            project_name=self.project_name,
            model_name="claude-3",
            deployment_name="deployment-2",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        deployments = self.manager.list_deployments(
            subscription_id=self.subscription_id,
            resource_group="rg-1",
        )

        self.assertEqual(len(deployments), 1)
        self.assertEqual(deployments[0]["resource_group"], "rg-1")

    def test_list_deployments_by_status(self):
        """Test filtering deployments by status"""
        self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            model_name="gpt-4",
            deployment_name="deployment-1",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        deployments = self.manager.list_deployments(
            subscription_id=self.subscription_id,
            status_filter=DeploymentStatus.RUNNING.value,
        )

        self.assertEqual(len(deployments), 1)
        self.assertEqual(deployments[0]["status"], DeploymentStatus.RUNNING.value)

    def test_check_endpoint_health(self):
        """Test endpoint health check"""
        # Deploy a model first
        self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            model_name="gpt-4",
            deployment_name="health-test",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        health = self.manager.check_endpoint_health(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            endpoint_name="health-test",
        )

        self.assertIsNotNone(health)
        self.assertEqual(health["status"], EndpointHealthStatus.HEALTHY.value)
        self.assertIn("response_time_ms", health)
        self.assertIn("availability", health)
        self.assertIn("metrics", health)
        self.assertIn("requests_per_second", health["metrics"])

    def test_check_endpoint_health_nonexistent(self):
        """Test health check for nonexistent endpoint"""
        with self.assertRaises(ValueError):
            self.manager.check_endpoint_health(
                subscription_id=self.subscription_id,
                resource_group=self.resource_group,
                endpoint_name="nonexistent",
            )

    def test_delete_deployment(self):
        """Test deployment deletion"""
        # Deploy a model first
        self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            model_name="gpt-4",
            deployment_name="delete-test",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        # Delete the deployment
        audit_record = self.manager.delete_deployment(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            deployment_name="delete-test",
            reason="Testing deletion",
        )

        self.assertIsNotNone(audit_record)
        self.assertEqual(audit_record["deployment_name"], "delete-test")
        self.assertEqual(audit_record["reason"], "Testing deletion")
        self.assertIn("audit_id", audit_record)
        self.assertIn("deleted_at", audit_record)

        # Verify deployment is deleted
        deployments = self.manager.list_deployments(
            subscription_id=self.subscription_id
        )
        self.assertEqual(len(deployments), 0)

    def test_delete_deployment_nonexistent(self):
        """Test deletion of nonexistent deployment"""
        with self.assertRaises(ValueError):
            self.manager.delete_deployment(
                subscription_id=self.subscription_id,
                resource_group=self.resource_group,
                project_name=self.project_name,
                deployment_name="nonexistent",
            )

    def test_audit_log_creation(self):
        """Test audit log is created for deletions"""
        # Deploy and delete
        self.manager.deploy_model(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            model_name="gpt-4",
            deployment_name="audit-test",
            model_version="2024-01-01",
            sku_name="Standard_DS2_v2",
        )

        self.manager.delete_deployment(
            subscription_id=self.subscription_id,
            resource_group=self.resource_group,
            project_name=self.project_name,
            deployment_name="audit-test",
            reason="Audit test",
        )

        logs = self.manager.get_audit_logs(subscription_id=self.subscription_id)
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["deployment_name"], "audit-test")


class TestCapabilityAggregator(unittest.TestCase):
    """Test cases for CapabilityAggregator"""

    def setUp(self):
        """Set up test fixtures"""
        self.aggregator = CapabilityAggregator()
        self.subscription_id = "test-subscription-123"

    def test_aggregate_capabilities(self):
        """Test capability aggregation"""
        resource_groups = ["rg-1", "rg-2", "rg-3"]

        result = self.aggregator.aggregate_capabilities(
            subscription_id=self.subscription_id,
            resource_groups=resource_groups,
        )

        self.assertIsNotNone(result)
        self.assertEqual(result["subscription_id"], self.subscription_id)
        self.assertIn("available_models", result)
        self.assertIn("compute_capabilities", result)
        self.assertIn("regional_availability", result)
        self.assertEqual(len(result["scanned_resources"]), 3)

    def test_aggregate_capabilities_has_models(self):
        """Test that aggregation includes known models"""
        result = self.aggregator.aggregate_capabilities(
            subscription_id=self.subscription_id,
            resource_groups=["rg-1"],
        )

        model_names = [m["name"] for m in result["available_models"]]
        self.assertIn("gpt-4", model_names)
        self.assertIn("claude-3", model_names)
        self.assertIn("llama-2", model_names)

    def test_aggregate_capabilities_with_filter(self):
        """Test capability aggregation with filter"""
        result = self.aggregator.aggregate_capabilities(
            subscription_id=self.subscription_id,
            resource_groups=["rg-1"],
            capability_filter="chat",
        )

        self.assertEqual(result["filter_applied"], "chat")

    def test_get_resource_utilization(self):
        """Test resource utilization retrieval"""
        result = self.aggregator.get_resource_utilization(
            subscription_id=self.subscription_id,
            resource_group="test-rg",
        )

        self.assertIsNotNone(result)
        self.assertIn("compute_utilization", result)
        self.assertIn("memory_utilization", result)
        self.assertIn("gpu_utilization", result)
        self.assertEqual(result["compute_utilization"]["percentage"], 75.0)


class TestEnumerations(unittest.TestCase):
    """Test enumeration definitions"""

    def test_deployment_status_values(self):
        """Test deployment status enum"""
        self.assertEqual(DeploymentStatus.RUNNING.value, "Running")
        self.assertEqual(DeploymentStatus.STOPPED.value, "Stopped")
        self.assertEqual(DeploymentStatus.FAILED.value, "Failed")

    def test_health_status_values(self):
        """Test health status enum"""
        self.assertEqual(EndpointHealthStatus.HEALTHY.value, "Healthy")
        self.assertEqual(EndpointHealthStatus.DEGRADED.value, "Degraded")
        self.assertEqual(EndpointHealthStatus.UNHEALTHY.value, "Unhealthy")


if __name__ == "__main__":
    unittest.main()
