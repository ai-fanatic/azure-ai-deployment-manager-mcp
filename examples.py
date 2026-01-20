"""
Examples demonstrating Azure AI Model Deployment Manager usage
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from server import MCPServer


async def example_deploy_model():
    """Example: Deploy a model to Azure AI Foundry"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Deploy Model")
    print("="*60)
    
    server = MCPServer()
    
    result = await server.handle_tool_call(
        "deploy_model",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_group": "my-ai-rg",
            "project_name": "ml-project",
            "model_name": "gpt-4",
            "deployment_name": "gpt4-prod",
            "model_version": "2024-01-01",
            "sku_name": "Standard_DS2_v2",
            "instance_count": 2,
        }
    )
    
    print("\nRequest:")
    print("  Tool: deploy_model")
    print("  Model: gpt-4")
    print("  Deployment Name: gpt4-prod")
    print("  SKU: Standard_DS2_v2")
    print("  Instances: 2")
    
    print("\nResponse:")
    if result["status"] == "success":
        dep = result["deployment"]
        print(f"  Status: ✓ {result['status']}")
        print(f"  Deployment ID: {dep['id']}")
        print(f"  Endpoint: {dep['endpoint']}")
        print(f"  Status: {dep['status']}")
        print(f"  Created: {dep['created_at']}")
    else:
        print(f"  Status: ✗ {result['status']}")
        print(f"  Error: {result.get('error')}")


async def example_list_deployments():
    """Example: List all deployments"""
    print("\n" + "="*60)
    print("EXAMPLE 2: List Deployments")
    print("="*60)
    
    server = MCPServer()
    
    # First deploy some models
    for i in range(2):
        await server.handle_tool_call(
            "deploy_model",
            {
                "subscription_id": "12345678-1234-1234-1234-123456789012",
                "resource_group": "my-ai-rg",
                "project_name": "ml-project",
                "model_name": f"model-{i+1}",
                "deployment_name": f"deployment-{i+1}",
                "model_version": "2024-01-01",
                "sku_name": "Standard_DS2_v2",
            }
        )
    
    # List deployments
    result = await server.handle_tool_call(
        "list_deployments",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "status_filter": "Running",
        }
    )
    
    print("\nRequest:")
    print("  Tool: list_deployments")
    print("  Filter: Running status")
    
    print("\nResponse:")
    if result["status"] == "success":
        print(f"  Status: ✓ {result['status']}")
        print(f"  Total Deployments: {result['count']}")
        print("\n  Deployments:")
        for dep in result["deployments"]:
            print(f"    - {dep['name']}")
            print(f"      Model: {dep['model']}")
            print(f"      Status: {dep['status']}")
            print(f"      SKU: {dep['sku']}")


async def example_check_endpoint():
    """Example: Check endpoint health"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Check Endpoint Health")
    print("="*60)
    
    server = MCPServer()
    
    # First deploy a model
    await server.handle_tool_call(
        "deploy_model",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_group": "my-ai-rg",
            "project_name": "ml-project",
            "model_name": "gpt-4",
            "deployment_name": "health-check-demo",
            "model_version": "2024-01-01",
            "sku_name": "Standard_DS2_v2",
        }
    )
    
    # Check health
    result = await server.handle_tool_call(
        "check_endpoint",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_group": "my-ai-rg",
            "endpoint_name": "health-check-demo",
            "include_metrics": True,
        }
    )
    
    print("\nRequest:")
    print("  Tool: check_endpoint")
    print("  Endpoint: health-check-demo")
    print("  Include Metrics: Yes")
    
    print("\nResponse:")
    if result["status"] == "success":
        print(f"  Status: ✓ {result['status']}")
        print(f"  Health Status: {result['health_status']}")
        print(f"  Response Time: {result['details']['response_time_ms']}ms")
        print(f"  Availability: {result['details']['availability']}%")
        print("\n  Performance Metrics:")
        for metric, value in result['metrics'].items():
            print(f"    - {metric}: {value}")


async def example_monitor_capabilities():
    """Example: Monitor capabilities across resources"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Monitor Capabilities")
    print("="*60)
    
    server = MCPServer()
    
    result = await server.handle_tool_call(
        "monitor_capabilities",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_groups": ["rg-east", "rg-west", "rg-eu"],
        }
    )
    
    print("\nRequest:")
    print("  Tool: monitor_capabilities")
    print("  Resource Groups: rg-east, rg-west, rg-eu")
    
    print("\nResponse:")
    if result["status"] == "success":
        caps = result["aggregated_capabilities"]
        print(f"  Status: ✓ {result['status']}")
        print(f"  Available Models: {len(caps['available_models'])}")
        print("\n  Models:")
        for model in caps['available_models'][:3]:  # Show first 3
            caps_list = ", ".join(model['capabilities'])
            print(f"    - {model['name']} ({model['provider']})")
            print(f"      Capabilities: {caps_list}")
        
        print("\n  Compute Options:")
        for resource_type, options in caps['compute_capabilities'].items():
            print(f"    - {resource_type}: {', '.join(options[:3])}")


async def example_delete_deployment():
    """Example: Delete a deployment with audit trail"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Delete Deployment")
    print("="*60)
    
    server = MCPServer()
    
    # First deploy a model
    await server.handle_tool_call(
        "deploy_model",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_group": "my-ai-rg",
            "project_name": "ml-project",
            "model_name": "gpt-4",
            "deployment_name": "to-be-deleted",
            "model_version": "2024-01-01",
            "sku_name": "Standard_DS2_v2",
        }
    )
    
    # Delete the deployment
    result = await server.handle_tool_call(
        "delete_deployment",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_group": "my-ai-rg",
            "project_name": "ml-project",
            "deployment_name": "to-be-deleted",
            "reason": "Cost optimization - consolidating deployments",
        }
    )
    
    print("\nRequest:")
    print("  Tool: delete_deployment")
    print("  Deployment: to-be-deleted")
    print("  Reason: Cost optimization - consolidating deployments")
    
    print("\nResponse:")
    if result["status"] == "success":
        print(f"  Status: ✓ {result['status']}")
        print("\n  Audit Trail:")
        audit = result["audit_trail"]
        print(f"    Audit ID: {audit['audit_id']}")
        print(f"    Deleted At: {audit['deleted_at']}")
        print(f"    Deleted By: {audit['deleted_by']}")
        print(f"    Reason: {audit['reason']}")


async def example_workflow():
    """Example: Complete workflow"""
    print("\n" + "="*60)
    print("EXAMPLE 6: Complete Workflow")
    print("="*60)
    
    server = MCPServer()
    
    print("\n1. Listing available tools...")
    tools = server.get_tools()
    print(f"   Found {len(tools)} tools:")
    for tool in tools:
        print(f"   - {tool['name']}")
    
    print("\n2. Deploying model...")
    deploy_result = await server.handle_tool_call(
        "deploy_model",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_group": "my-ai-rg",
            "project_name": "ml-project",
            "model_name": "gpt-4",
            "deployment_name": "workflow-demo",
            "model_version": "2024-01-01",
            "sku_name": "Standard_DS2_v2",
        }
    )
    print(f"   ✓ Deployment created: {deploy_result['deployment']['name']}")
    
    print("\n3. Checking endpoint health...")
    health_result = await server.handle_tool_call(
        "check_endpoint",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_group": "my-ai-rg",
            "endpoint_name": "workflow-demo",
        }
    )
    print(f"   ✓ Endpoint health: {health_result['health_status']}")
    
    print("\n4. Monitoring capabilities...")
    caps_result = await server.handle_tool_call(
        "monitor_capabilities",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
            "resource_groups": ["my-ai-rg"],
        }
    )
    print(f"   ✓ Found {len(caps_result['aggregated_capabilities']['available_models'])} models")
    
    print("\n5. Listing deployments...")
    list_result = await server.handle_tool_call(
        "list_deployments",
        {
            "subscription_id": "12345678-1234-1234-1234-123456789012",
        }
    )
    print(f"   ✓ Found {list_result['count']} deployments")
    
    print("\n✓ Workflow completed successfully!")


async def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("Azure AI Model Deployment Manager - Examples")
    print("="*60)
    
    await example_deploy_model()
    await example_list_deployments()
    await example_check_endpoint()
    await example_monitor_capabilities()
    await example_delete_deployment()
    await example_workflow()
    
    print("\n" + "="*60)
    print("All examples completed!")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
