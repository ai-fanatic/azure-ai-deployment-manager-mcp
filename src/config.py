"""
Configuration management for Azure AI Deployment Manager
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for Azure AI Deployment Manager"""

    # Azure Configuration
    AZURE_SUBSCRIPTION_ID: str = os.getenv("AZURE_SUBSCRIPTION_ID", "")
    AZURE_RESOURCE_GROUP: str = os.getenv("AZURE_RESOURCE_GROUP", "")
    AZURE_PROJECT_NAME: str = os.getenv("AZURE_PROJECT_NAME", "")
    AZURE_TENANT_ID: str = os.getenv("AZURE_TENANT_ID", "")
    AZURE_CLIENT_ID: str = os.getenv("AZURE_CLIENT_ID", "")
    AZURE_CLIENT_SECRET: str = os.getenv("AZURE_CLIENT_SECRET", "")

    # Azure AI Foundry Configuration
    AZURE_AI_FOUNDRY_ENDPOINT: str = os.getenv(
        "AZURE_AI_FOUNDRY_ENDPOINT",
        "https://eastus.inference.ml.azure.com"
    )
    AZURE_OPENAI_API_KEY: str = os.getenv("AZURE_OPENAI_API_KEY", "")

    # Server Configuration
    MCP_SERVER_PORT: int = int(os.getenv("MCP_SERVER_PORT", "8000"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Azure Storage
    AZURE_STORAGE_CONNECTION_STRING: str = os.getenv(
        "AzureWebJobsStorage",
        "UseDevelopmentStorage=true"
    )

    # Application Insights
    APPLICATIONINSIGHTS_CONNECTION_STRING: str = os.getenv(
        "APPLICATIONINSIGHTS_CONNECTION_STRING",
        ""
    )

    # API Configuration
    API_TIMEOUT_SECONDS: int = int(os.getenv("API_TIMEOUT_SECONDS", "30"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    RETRY_DELAY_SECONDS: int = int(os.getenv("RETRY_DELAY_SECONDS", "2"))

    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration"""
        required_fields = [
            "AZURE_SUBSCRIPTION_ID",
            "AZURE_RESOURCE_GROUP",
            "AZURE_PROJECT_NAME",
        ]

        missing_fields = []
        for field in required_fields:
            if not getattr(cls, field):
                missing_fields.append(field)

        if missing_fields:
            print(f"Warning: Missing configuration fields: {', '.join(missing_fields)}")
            print("Some functionality may not work correctly without these configurations.")

        return len(missing_fields) == 0

    @classmethod
    def get_dict(cls) -> dict:
        """Get configuration as dictionary"""
        return {
            key: getattr(cls, key)
            for key in dir(cls)
            if not key.startswith("_") and key.isupper()
        }


class DeploymentConfig:
    """Configuration for deployment operations"""

    DEFAULT_SKU: str = "Standard_DS2_v2"
    DEFAULT_INSTANCE_COUNT: int = 1
    MAX_INSTANCE_COUNT: int = 10
    DEPLOYMENT_TIMEOUT_MINUTES: int = 60
    HEALTH_CHECK_INTERVAL_SECONDS: int = 30

    # Supported regions
    SUPPORTED_REGIONS: list[str] = [
        "eastus",
        "westus",
        "northeurope",
        "southcentralus",
        "ukwest",
        "japaneast",
        "canadacentral",
    ]

    # Supported SKUs
    SUPPORTED_SKUS: list[str] = [
        "Standard_D2s_v3",
        "Standard_DS2_v2",
        "Standard_D4s_v3",
        "Standard_DS3_v2",
        "Standard_E2s_v3",
        "Standard_ES2_v3",
        "Standard_NC6s_v2",
        "Standard_NC12s_v2",
    ]

    @classmethod
    def validate_sku(cls, sku: str) -> bool:
        """Validate if SKU is supported"""
        return sku in cls.SUPPORTED_SKUS

    @classmethod
    def validate_region(cls, region: str) -> bool:
        """Validate if region is supported"""
        return region.lower() in cls.SUPPORTED_REGIONS


if __name__ == "__main__":
    # Print current configuration
    print("Current Configuration:")
    for key, value in Config.get_dict().items():
        # Mask sensitive values
        if "SECRET" in key or "KEY" in key or "PASSWORD" in key:
            print(f"{key}: {'*' * 8}")
        else:
            print(f"{key}: {value}")

    # Validate configuration
    is_valid = Config.validate()
    print(f"\nConfiguration Valid: {is_valid}")
