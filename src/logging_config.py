"""
Logging configuration for Azure AI Deployment Manager
"""

import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime

from config import Config


def setup_logging():
    """Configure logging for the application"""
    
    # Create logs directory if it doesn't exist
    logs_dir = Path(__file__).parent.parent / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Get log level from config
    log_level = getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO)
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # File handler - all logs
    file_handler = logging.handlers.RotatingFileHandler(
        logs_dir / "azure_ai_deployment.log",
        maxBytes=10485760,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(file_handler)
    
    # File handler - errors only
    error_handler = logging.handlers.RotatingFileHandler(
        logs_dir / "errors.log",
        maxBytes=10485760,  # 10MB
        backupCount=5
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(error_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(simple_formatter)
    root_logger.addHandler(console_handler)
    
    # Set specific loggers
    logging.getLogger("azure").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    
    # Application logger
    app_logger = logging.getLogger("azure_ai_deployment")
    app_logger.setLevel(log_level)
    
    return app_logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)


# Audit logger for tracking important operations
class AuditLogger:
    """Specialized logger for audit trail"""
    
    def __init__(self):
        self.logger = logging.getLogger("audit")
        logs_dir = Path(__file__).parent.parent / "logs"
        logs_dir.mkdir(exist_ok=True)
        
        handler = logging.handlers.RotatingFileHandler(
            logs_dir / "audit.log",
            maxBytes=10485760,  # 10MB
            backupCount=10
        )
        formatter = logging.Formatter(
            '%(asctime)s - AUDIT - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log_deployment_creation(self, deployment_id: str, deployment_name: str, 
                                model_name: str, resource_group: str):
        """Log deployment creation"""
        self.logger.info(
            f"DEPLOYMENT_CREATED: id={deployment_id}, name={deployment_name}, "
            f"model={model_name}, resource_group={resource_group}"
        )
    
    def log_deployment_deletion(self, deployment_id: str, deployment_name: str,
                                reason: str, deleted_by: str):
        """Log deployment deletion"""
        self.logger.info(
            f"DEPLOYMENT_DELETED: id={deployment_id}, name={deployment_name}, "
            f"reason={reason}, deleted_by={deleted_by}"
        )
    
    def log_endpoint_check(self, endpoint_name: str, status: str, 
                          response_time_ms: int):
        """Log endpoint health check"""
        self.logger.info(
            f"ENDPOINT_CHECK: name={endpoint_name}, status={status}, "
            f"response_time_ms={response_time_ms}"
        )
    
    def log_capability_scan(self, resource_groups: list, capability_count: int):
        """Log capability scanning"""
        self.logger.info(
            f"CAPABILITY_SCAN: resource_groups={','.join(resource_groups)}, "
            f"capabilities_found={capability_count}"
        )


# Initialize audit logger
audit_logger = AuditLogger()


if __name__ == "__main__":
    # Test logging
    logger = setup_logging()
    logger.info("Logging configured successfully")
    logger.debug("This is a debug message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    
    audit_logger.log_deployment_creation(
        "test-123",
        "test-deployment",
        "gpt-4",
        "test-rg"
    )
