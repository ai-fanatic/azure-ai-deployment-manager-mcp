# Quick Start Guide

Get the Azure AI Model Deployment Manager running in minutes!

## 5-Minute Setup

### 1. Clone Repository
```bash
git clone https://github.com/your-org/azure-ai-deployment-manager.git
cd azure-ai-deployment-manager
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Settings
```bash
# Copy example configuration
cp local.settings.json.example local.settings.json

# Edit with your Azure credentials
# Update: AZURE_SUBSCRIPTION_ID, AZURE_RESOURCE_GROUP, etc.
```

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test
pytest tests/test_tools.py::TestDeploymentManager::test_deploy_model_success -v
```

## Running Examples

```bash
python examples.py
```

## Using the MCP Server

### Start the Server
```bash
python -m src.server
```

### Deploy a Model
```python
import asyncio
from src.server import MCPServer

async def main():
    server = MCPServer()
    result = await server.handle_tool_call(
        "deploy_model",
        {
            "subscription_id": "your-sub-id",
            "resource_group": "your-rg",
            "project_name": "your-project",
            "model_name": "gpt-4",
            "deployment_name": "my-deployment",
            "model_version": "2024-01-01",
            "sku_name": "Standard_DS2_v2",
        }
    )
    print(result)

asyncio.run(main())
```

## Available Tools

1. **deploy_model** - Deploy AI models to Azure AI Foundry
2. **list_deployments** - Query deployments across resource groups
3. **check_endpoint** - Monitor endpoint health and status
4. **monitor_capabilities** - Aggregate capabilities across resources
5. **delete_deployment** - Safe deletion with audit trail

## Common Commands

```bash
# View available tools
python -c "from src.server import MCPServer; import json; server = MCPServer(); print(json.dumps(server.get_tools(), indent=2))"

# Run specific test class
pytest tests/test_tools.py::TestDeploymentManager -v

# Run tests with coverage
pytest --cov=src tests/

# Check code style
pylint src/

# Format code
black src/ tests/
```

## Troubleshooting

### Import Errors
```python
# Add src to path
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))
```

### Azure Authentication
```bash
# Login to Azure
az login

# Set default subscription
az account set --subscription "your-subscription-id"

# Verify authentication
az account show
```

### Missing Dependencies
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
```

## Next Steps

- Read the [README.md](README.md) for detailed documentation
- Check [examples.py](examples.py) for usage examples
- Review [src/server.py](src/server.py) for implementation details
- Deploy to Azure Functions following the deployment guide

## Documentation

- **README.md** - Complete project documentation
- **examples.py** - Practical usage examples
- **src/server.py** - MCP server implementation
- **src/tools.py** - Core deployment tools
- **src/config.py** - Configuration management

## Support

For issues or questions:
1. Check the troubleshooting section in [README.md](README.md)
2. Review test files for usage patterns
3. Check Azure documentation for specific services
4. Open an issue on GitHub

---

Happy deploying! 🚀
