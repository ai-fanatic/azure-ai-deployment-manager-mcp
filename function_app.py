"""
Azure Functions entry point for Azure AI Deployment Manager MCP Server
"""

import azure.functions as func
import json
import asyncio
from src.server import MCPServer

app = func.FunctionApp()

# Initialize MCP server
mcp_server = MCPServer()


@app.route(route="deploy_model", methods=["POST"])
async def deploy_model(req: func.HttpRequest) -> func.HttpResponse:
    """HTTP endpoint for deploying models"""
    try:
        req_body = req.get_json()
        
        result = await mcp_server.handle_tool_call(
            "deploy_model",
            req_body
        )
        
        return func.HttpResponse(
            json.dumps(result),
            status_code=200 if result.get("status") == "success" else 400,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "error": str(e)
            }),
            status_code=500,
            mimetype="application/json"
        )


@app.route(route="list_deployments", methods=["POST"])
async def list_deployments(req: func.HttpRequest) -> func.HttpResponse:
    """HTTP endpoint for listing deployments"""
    try:
        req_body = req.get_json()
        
        result = await mcp_server.handle_tool_call(
            "list_deployments",
            req_body
        )
        
        return func.HttpResponse(
            json.dumps(result),
            status_code=200 if result.get("status") == "success" else 400,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "error": str(e)
            }),
            status_code=500,
            mimetype="application/json"
        )


@app.route(route="check_endpoint", methods=["POST"])
async def check_endpoint(req: func.HttpRequest) -> func.HttpResponse:
    """HTTP endpoint for checking endpoint health"""
    try:
        req_body = req.get_json()
        
        result = await mcp_server.handle_tool_call(
            "check_endpoint",
            req_body
        )
        
        return func.HttpResponse(
            json.dumps(result),
            status_code=200 if result.get("status") == "success" else 400,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "error": str(e)
            }),
            status_code=500,
            mimetype="application/json"
        )


@app.route(route="monitor_capabilities", methods=["POST"])
async def monitor_capabilities(req: func.HttpRequest) -> func.HttpResponse:
    """HTTP endpoint for monitoring capabilities"""
    try:
        req_body = req.get_json()
        
        result = await mcp_server.handle_tool_call(
            "monitor_capabilities",
            req_body
        )
        
        return func.HttpResponse(
            json.dumps(result),
            status_code=200 if result.get("status") == "success" else 400,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "error": str(e)
            }),
            status_code=500,
            mimetype="application/json"
        )


@app.route(route="delete_deployment", methods=["POST"])
async def delete_deployment(req: func.HttpRequest) -> func.HttpResponse:
    """HTTP endpoint for deleting deployments"""
    try:
        req_body = req.get_json()
        
        result = await mcp_server.handle_tool_call(
            "delete_deployment",
            req_body
        )
        
        return func.HttpResponse(
            json.dumps(result),
            status_code=200 if result.get("status") == "success" else 400,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "error": str(e)
            }),
            status_code=500,
            mimetype="application/json"
        )


@app.route(route="tools", methods=["GET"])
async def get_tools(req: func.HttpRequest) -> func.HttpResponse:
    """HTTP endpoint for retrieving available tools"""
    try:
        tools = mcp_server.get_tools()
        
        return func.HttpResponse(
            json.dumps({
                "status": "success",
                "tools": tools,
                "count": len(tools)
            }),
            status_code=200,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({
                "status": "error",
                "error": str(e)
            }),
            status_code=500,
            mimetype="application/json"
        )


@app.route(route="health", methods=["GET"])
async def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """Health check endpoint"""
    return func.HttpResponse(
        json.dumps({
            "status": "healthy",
            "version": "1.0.0",
            "tools_available": len(mcp_server.get_tools())
        }),
        status_code=200,
        mimetype="application/json"
    )
