# Azure AI Model Deployment Manager - MCP Server

A Model Context Protocol (MCP) server for managing Azure AI model deployments, monitoring endpoints, and aggregating capabilities across Azure AI Foundry resources.

## Overview

The Azure AI Model Deployment Manager provides a comprehensive solution for:

- **Deploy Models**: Deploy AI models to Azure AI Foundry with configurable SKUs and instance counts
- **List Deployments**: Query all model deployments with filtering by resource group, project, or status
- **Monitor Endpoints**: Check endpoint health and performance metrics in real-time
- **Aggregate Capabilities**: Aggregate and monitor AI capabilities across multiple Azure AI resources
- **Safe Deletion**: Delete deployments with built-in audit trail and safety checks

## Features

### 1. Model Deployment (`deploy_model`)
- Deploy AI models to Azure AI Foundry
- Configure compute SKU and instance count
- Automatic endpoint generation
- Real-time deployment tracking

### 2. Deployment Listing (`list_deployments`)
- List all deployments across resource groups
- Filter by resource group, project, or status
- Comprehensive deployment details including endpoints
- Status tracking (Running, Stopped, Failed)

### 3. Endpoint Monitoring (`check_endpoint`)
- Real-time endpoint health status
- Performance metrics (response time, latency percentiles)
- Availability tracking
- Request rate monitoring

### 4. Capability Monitoring (`monitor_capabilities`)
- Aggregate available models across regions
- Monitor compute resources (CPU, GPU, memory)
- Track regional availability
- Identify deployment opportunities

### 5. Safe Deployment Deletion (`delete_deployment`)
- Safe deployment removal
- Audit trail logging
- Reason tracking
- Prevents accidental deletions

## Project Structure

```
azure-ai-deployment-manager/
├── src/
│   ├── __init__.py
│   ├── server.py                 # MCP server implementation
│   ├── tools.py                  # Core deployment management tools
│   ├── config.py                 # Configuration management
│   └── logging_config.py         # Logging setup
├── tests/
│   ├── __init__.py
│   ├── test_tools.py             # Unit tests for tools
│   └── test_server.py            # Unit tests for server
├── logs/                         # Application logs
├── requirements.txt              # Python dependencies
├── host.json                     # Azure Functions configuration
├── local.settings.json           # Local environment configuration
├── .env.example                  # Example environment variables
├── .gitignore
└── README.md                     # This file
```

## Prerequisites

### System Requirements
- Python 3.11 or later
- pip package manager
- Git (for version control)

### Azure Requirements
- Azure subscription
- Azure AI Foundry project
- Appropriate Azure RBAC permissions:
  - `Microsoft.MachineLearning/workspaces/read`
  - `Microsoft.MachineLearning/workspaces/write`
  - `Microsoft.Authorization/roleAssignments/read`

### Environment Setup
Ensure the following environment variables are configured:

```
AZURE_SUBSCRIPTION_ID=your-subscription-id
AZURE_RESOURCE_GROUP=your-resource-group
AZURE_PROJECT_NAME=your-ai-project
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-service-principal-id
AZURE_CLIENT_SECRET=your-service-principal-secret
AZURE_AI_FOUNDRY_ENDPOINT=https://your-region.inference.ml.azure.com
AZURE_OPENAI_API_KEY=your-api-key
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/azure-ai-deployment-manager.git
cd azure-ai-deployment-manager
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Copy and update the configuration files:

```bash
cp local.settings.json.example local.settings.json
# Edit local.settings.json with your Azure credentials
```

Or create a `.env` file:

```bash
cp .env.example .env
# Edit .env with your configuration
```

## Local Testing

### Run Unit Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_tools.py -v

# Run specific test
pytest tests/test_tools.py::TestDeploymentManager::test_deploy_model_success -v
```

### Test Output Example

```
tests/test_tools.py::TestDeploymentManager::test_deploy_model_success PASSED
tests/test_tools.py::TestDeploymentManager::test_list_deployments_all PASSED
tests/test_tools.py::TestDeploymentManager::test_check_endpoint_health PASSED
tests/test_tools.py::TestDeploymentManager::test_delete_deployment PASSED
tests/test_tools.py::TestCapabilityAggregator::test_aggregate_capabilities PASSED

====== 12 passed in 2.34s ======
```

### Manual Testing with Python

```python
import asyncio
from src.server import MCPServer

async def test_deployment():
    server = MCPServer()
    
    # Deploy a model
    result = await server.handle_tool_call(
        "deploy_model",
        {
            "subscription_id": "test-sub",
            "resource_group": "test-rg",
            "project_name": "test-proj",
            "model_name": "gpt-4",
            "deployment_name": "test-deployment",
            "model_version": "2024-01-01",
            "sku_name": "Standard_DS2_v2",
            "instance_count": 2,
        }
    )
    print(result)

asyncio.run(test_deployment())
```

### Testing with cURL

```bash
# Start the MCP server
python -m src.server

# In another terminal, send requests
curl -X POST http://localhost:8000/tool_call \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "deploy_model",
    "input": {
      "subscription_id": "test-sub",
      "resource_group": "test-rg",
      "project_name": "test-proj",
      "model_name": "gpt-4",
      "deployment_name": "test-deployment",
      "model_version": "2024-01-01",
      "sku_name": "Standard_DS2_v2"
    }
  }'
```

## Usage Examples

### Deploy a Model

```python
from src.server import MCPServer
import asyncio

async def deploy_example():
    server = MCPServer()
    
    result = await server.handle_tool_call(
        "deploy_model",
        {
            "subscription_id": "abc123def456",
            "resource_group": "my-ai-rg",
            "project_name": "ml-project",
            "model_name": "gpt-4",
            "deployment_name": "gpt4-prod",
            "model_version": "2024-01-15",
            "sku_name": "Standard_DS2_v2",
            "instance_count": 3,
        }
    )
    
    print(f"Deployment Status: {result['deployment']['status']}")
    print(f"Endpoint: {result['deployment']['endpoint']}")

asyncio.run(deploy_example())
```

### List All Deployments

```python
async def list_example():
    server = MCPServer()
    
    result = await server.handle_tool_call(
        "list_deployments",
        {
            "subscription_id": "abc123def456",
            "status_filter": "Running",
        }
    )
    
    print(f"Found {result['count']} running deployments")
    for dep in result['deployments']:
        print(f"  - {dep['name']}: {dep['status']}")

asyncio.run(list_example())
```

### Check Endpoint Health

```python
async def health_check_example():
    server = MCPServer()
    
    result = await server.handle_tool_call(
        "check_endpoint",
        {
            "subscription_id": "abc123def456",
            "resource_group": "my-ai-rg",
            "endpoint_name": "gpt4-prod",
            "include_metrics": True,
        }
    )
    
    print(f"Endpoint: {result['endpoint']}")
    print(f"Status: {result['health_status']}")
    print(f"Response Time: {result['details']['response_time_ms']}ms")

asyncio.run(health_check_example())
```

### Monitor Capabilities

```python
async def capabilities_example():
    server = MCPServer()
    
    result = await server.handle_tool_call(
        "monitor_capabilities",
        {
            "subscription_id": "abc123def456",
            "resource_groups": ["rg1", "rg2", "rg3"],
            "capability_filter": "chat",
        }
    )
    
    caps = result['aggregated_capabilities']
    print(f"Available Models: {len(caps['available_models'])}")
    print(f"Supported Regions: {len(caps['regional_availability'])}")

asyncio.run(capabilities_example())
```

### Delete Deployment

```python
async def delete_example():
    server = MCPServer()
    
    result = await server.handle_tool_call(
        "delete_deployment",
        {
            "subscription_id": "abc123def456",
            "resource_group": "my-ai-rg",
            "project_name": "ml-project",
            "deployment_name": "gpt4-prod",
            "reason": "Cost optimization - consolidating to fewer deployments",
        }
    )
    
    print(f"Deployment deleted")
    print(f"Audit ID: {result['audit_trail']['audit_id']}")
    print(f"Deleted at: {result['audit_trail']['deleted_at']}")

asyncio.run(delete_example())
```

## Azure Deployment

### Prerequisites

- Azure CLI installed and configured
- Azure Functions Core Tools installed
- Appropriate Azure permissions

### Deployment Steps

1. **Create Function App**

```bash
# Create resource group
az group create \
  --name azure-ai-deployment-rg \
  --location eastus

# Create storage account
az storage account create \
  --name storageaccountname \
  --resource-group azure-ai-deployment-rg \
  --location eastus

# Create Function App
az functionapp create \
  --resource-group azure-ai-deployment-rg \
  --consumption-plan-location eastus \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --name azure-ai-deployment-func \
  --storage-account storageaccountname
```

2. **Deploy Code**

```bash
# Install Azure Functions Core Tools
npm install -g azure-functions-core-tools@4 --unsafe-perm true

# Deploy
func azure functionapp publish azure-ai-deployment-func --build remote
```

3. **Configure Application Settings**

```bash
az functionapp config appsettings set \
  --name azure-ai-deployment-func \
  --resource-group azure-ai-deployment-rg \
  --settings \
    AZURE_SUBSCRIPTION_ID="your-subscription-id" \
    AZURE_RESOURCE_GROUP="your-resource-group" \
    AZURE_PROJECT_NAME="your-project" \
    AZURE_TENANT_ID="your-tenant-id" \
    AZURE_CLIENT_ID="your-client-id" \
    AZURE_CLIENT_SECRET="your-client-secret"
```

## Security Considerations

### Authentication & Authorization

1. **Service Principal**: Use Azure service principals for automated deployments
2. **Managed Identity**: Leverage Azure Managed Identity when running on Azure
3. **RBAC**: Implement least privilege access control

```bash
# Create service principal
az ad sp create-for-rbac --name azure-ai-deployment-manager
```

### Secrets Management

1. **Azure Key Vault**: Store sensitive credentials in Key Vault
2. **Environment Variables**: Use managed identities instead of storing secrets
3. **Rotation**: Implement regular credential rotation

```bash
# Store secret in Key Vault
az keyvault secret set \
  --vault-name my-keyvault \
  --name api-key \
  --value your-secret-value
```

### Network Security

1. **Virtual Networks**: Deploy within VNets for network isolation
2. **Firewall Rules**: Configure firewall restrictions
3. **Private Endpoints**: Use private endpoints for Azure services

### Audit & Compliance

1. **Audit Logs**: All operations logged in `logs/audit.log`
2. **Retention**: Maintain logs for compliance periods
3. **Monitoring**: Set up Azure Monitor alerts

Example audit log entry:
```
2024-01-20 10:30:45,123 - AUDIT - DEPLOYMENT_DELETED: id=abc-123, name=old-deployment, reason=Cost optimization, deleted_by=user@example.com
```

## Logging

### Log Levels

The application supports standard logging levels:
- `DEBUG`: Detailed diagnostic information
- `INFO`: General informational messages
- `WARNING`: Warning messages
- `ERROR`: Error messages

### Log Files

- `logs/azure_ai_deployment.log`: Main application log
- `logs/errors.log`: Errors only
- `logs/audit.log`: Audit trail for important operations

### Changing Log Level

Update `LOG_LEVEL` in environment configuration:

```bash
# In local.settings.json
{
  "Values": {
    "LOG_LEVEL": "DEBUG"
  }
}
```

## Troubleshooting

### Common Issues

#### 1. Authentication Failures

```
Error: AADSTS700016: Application with identifier 'xxx' was not found in the directory
```

**Solution**: Verify Azure credentials and service principal configuration

```bash
az ad sp show --id your-client-id
```

#### 2. Quota Exceeded

```
Error: Quota exceeded for SKU Standard_DS2_v2
```

**Solution**: Request quota increase or use different SKU

```bash
# Check current quotas
az vm list-skus --location eastus --output table
```

#### 3. Network Connectivity

```
Error: Connection timeout to Azure AI Foundry endpoint
```

**Solution**: Check network connectivity and firewall rules

```bash
curl -I https://your-region.inference.ml.azure.com
```

### Debug Mode

Enable debug logging for troubleshooting:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Create a feature branch
2. Add tests for new functionality
3. Ensure all tests pass
4. Submit a pull request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues, questions, or contributions:
- GitHub Issues: https://github.com/your-org/azure-ai-deployment-manager/issues
- Documentation: https://docs.microsoft.com/en-us/azure/ai-services/
- Azure Support: https://azure.microsoft.com/en-us/support/

## Changelog

### Version 1.0.0 (2024-01-20)
- Initial release
- Implemented 5 core tools
- Added comprehensive testing
- Created documentation
- Set up GitHub repository

## Related Resources

- [Azure AI Foundry Documentation](https://learn.microsoft.com/en-us/azure/ai-foundry/)
- [Model Context Protocol Specification](https://modelcontextprotocol.io/)
- [Azure SDK for Python](https://github.com/Azure/azure-sdk-for-python)
- [Azure CLI Reference](https://docs.microsoft.com/en-us/cli/azure/reference-index)
