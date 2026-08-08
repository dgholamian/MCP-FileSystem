"""
Simple Filesystem MCP Server
A beginner-friendly MCP server for file operations in Python
"""

import asyncio
import os
import sys
import shutil
from pathlib import Path
from typing import Any
from datetime import datetime

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types


# The directory this server will manage
WORKSPACE_DIR = Path(os.getenv("WORKSPACE_DIR", os.getcwd()))


def validate_path(file_path: str) -> Path:
    """
    Validate that the path is within the workspace directory.
    Prevents path traversal attacks.
    """
    full_path = (WORKSPACE_DIR / file_path).resolve()
    
    # Security check: ensure path is within workspace
    if not str(full_path).startswith(str(WORKSPACE_DIR.resolve())):
        raise ValueError("Access denied: path is outside workspace directory")
    
    return full_path


# Handler for listing available tools
async def handle_list_tools(
    context: Any,
    params: types.PaginatedRequestParams | None
) -> types.ListToolsResult:
    """List available tools"""
    return types.ListToolsResult(
        tools=[
            types.Tool(
                name="read_file",
                description="Read the contents of a file from the workspace directory",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Relative path to the file within the workspace"
                        }
                    },
                    "required": ["path"]
                }
            ),
            types.Tool(
                name="write_file",
                description="Write content to a file in the workspace directory (creates or overwrites)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Relative path to the file within the workspace"
                        },
                        "content": {
                            "type": "string",
                            "description": "Content to write to the file"
                        }
                    },
                    "required": ["path", "content"]
                }
            ),
            types.Tool(
                name="list_files",
                description="List all files and directories in a given path",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Relative path to list (defaults to workspace root)",
                            "default": "."
                        }
                    }
                }
            ),
            types.Tool(
                name="rename_file",
                description="Rename a file or directory",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "old_path": {"type": "string", "description": "Current path"},
                        "new_path": {"type": "string", "description": "New path"}
                    },
                    "required": ["old_path", "new_path"]
                }
            ),
            types.Tool(
                name="move_file",
                description="Move a file or directory to a different location",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "source": {"type": "string", "description": "Source path"},
                        "destination": {"type": "string", "description": "Destination path"}
                    },
                    "required": ["source", "destination"]
                }
            ),
            types.Tool(
                name="delete_file",
                description="Delete a file",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to file to delete"}
                    },
                    "required": ["path"]
                }
            ),
            types.Tool(
                name="create_directory",
                description="Create a new directory",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to new directory"}
                    },
                    "required": ["path"]
                }
            ),
            types.Tool(
                name="delete_directory",
                description="Delete a directory and all its contents",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to directory to delete"}
                    },
                    "required": ["path"]
                }
            ),
            types.Tool(
                name="file_exists",
                description="Check if a file or directory exists",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to check"}
                    },
                    "required": ["path"]
                }
            ),
            types.Tool(
                name="get_file_info",
                description="Get detailed information about a file or directory",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to file or directory"}
                    },
                    "required": ["path"]
                }
            ),
            types.Tool(
                name="search_files",
                description="Search for files by name pattern",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "pattern": {"type": "string", "description": "Filename pattern (supports wildcards)"},
                        "path": {"type": "string", "description": "Starting path (defaults to root)", "default": "."}
                    },
                    "required": ["pattern"]
                }
            ),
            types.Tool(
                name="search_content",
                description="Search for text inside files",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "Text to search for"},
                        "path": {"type": "string", "description": "Starting path (defaults to root)", "default": "."}
                    },
                    "required": ["text"]
                }
            ),
            types.Tool(
                name="append_file",
                description="Append content to the end of a file",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Path to file"},
                        "content": {"type": "string", "description": "Content to append"}
                    },
                    "required": ["path", "content"]
                }
            ),
            types.Tool(
                name="list_directory_tree",
                description="List the full directory tree structure",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Starting path (defaults to root)", "default": "."},
                        "max_depth": {"type": "integer", "description": "Maximum depth to traverse", "default": 3}
                    }
                }
            )
        ]
    )


# Handler for tool calls
async def handle_call_tool(
    context: Any,
    params: types.CallToolRequestParams
) -> types.CallToolResult:
    """Handle tool calls"""
    
    tool_name = params.name
    arguments = params.arguments or {}
    
    # Tool 1: Read a file
    if tool_name == "read_file":
        try:
            path = arguments.get("path")
            if not path:
                return types.CallToolResult(
                    content=[
                        types.TextContent(
                            type="text",
                            text="Error: path is required"
                        )
                    ]
                )
            
            full_path = validate_path(path)
            content = full_path.read_text(encoding='utf-8')
            
            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"File: {path}\n\n{content}"
                    )
                ]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"Error reading file: {str(e)}"
                    )
                ],
                isError=True
            )
    
    # Tool 2: Write to a file
    elif tool_name == "write_file":
        try:
            path = arguments.get("path")
            content = arguments.get("content")
            
            if not path:
                return types.CallToolResult(
                    content=[
                        types.TextContent(
                            type="text",
                            text="Error: path is required"
                        )
                    ]
                )
            if content is None:
                return types.CallToolResult(
                    content=[
                        types.TextContent(
                            type="text",
                            text="Error: content is required"
                        )
                    ]
                )
            
            full_path = validate_path(path)
            
            # Create parent directory if it doesn't exist
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write file
            full_path.write_text(content, encoding='utf-8')
            
            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"Successfully wrote to {path}"
                    )
                ]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"Error writing file: {str(e)}"
                    )
                ],
                isError=True
            )
    
    # Tool 3: List files in a directory
    elif tool_name == "list_files":
        try:
            path = arguments.get("path", ".")
            
            full_path = validate_path(path)
            
            # List directory contents
            entries = []
            for item in full_path.iterdir():
                icon = "📁" if item.is_dir() else "📄"
                relative_path = str(Path(path) / item.name)
                entries.append(f"{icon} {relative_path}")
            
            file_list = "\n".join(entries) if entries else "(empty)"
            
            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"Files in {path}:\n\n{file_list}"
                    )
                ]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"Error listing files: {str(e)}"
                    )
                ],
                isError=True
            )
    
    # Tool 4: Rename file
    elif tool_name == "rename_file":
        try:
            old_path = arguments.get("old_path")
            new_path = arguments.get("new_path")
            
            if not old_path or not new_path:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: old_path and new_path are required")]
                )
            
            old_full = validate_path(old_path)
            new_full = validate_path(new_path)
            
            old_full.rename(new_full)
            
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Successfully renamed {old_path} to {new_path}")]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error renaming file: {str(e)}")],
                isError=True
            )
    
    # Tool 5: Move file
    elif tool_name == "move_file":
        try:
            source = arguments.get("source")
            destination = arguments.get("destination")
            
            if not source or not destination:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: source and destination are required")]
                )
            
            source_full = validate_path(source)
            dest_full = validate_path(destination)
            
            shutil.move(str(source_full), str(dest_full))
            
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Successfully moved {source} to {destination}")]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error moving file: {str(e)}")],
                isError=True
            )
    
    # Tool 6: Delete file
    elif tool_name == "delete_file":
        try:
            path = arguments.get("path")
            if not path:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: path is required")]
                )
            
            full_path = validate_path(path)
            
            if full_path.is_file():
                full_path.unlink()
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text=f"Successfully deleted file {path}")]
                )
            else:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text=f"Error: {path} is not a file")],
                    isError=True
                )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error deleting file: {str(e)}")],
                isError=True
            )
    
    # Tool 7: Create directory
    elif tool_name == "create_directory":
        try:
            path = arguments.get("path")
            if not path:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: path is required")]
                )
            
            full_path = validate_path(path)
            full_path.mkdir(parents=True, exist_ok=True)
            
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Successfully created directory {path}")]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error creating directory: {str(e)}")],
                isError=True
            )
    
    # Tool 8: Delete directory
    elif tool_name == "delete_directory":
        try:
            path = arguments.get("path")
            if not path:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: path is required")]
                )
            
            full_path = validate_path(path)
            
            if full_path.is_dir():
                shutil.rmtree(str(full_path))
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text=f"Successfully deleted directory {path} and all its contents")]
                )
            else:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text=f"Error: {path} is not a directory")],
                    isError=True
                )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error deleting directory: {str(e)}")],
                isError=True
            )
    
    # Tool 9: File exists
    elif tool_name == "file_exists":
        try:
            path = arguments.get("path")
            if not path:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: path is required")]
                )
            
            full_path = validate_path(path)
            exists = full_path.exists()
            
            return types.CallToolResult(
                content=[types.TextContent(
                    type="text",
                    text=f"{'✓' if exists else '✗'} {path} {'exists' if exists else 'does not exist'}"
                )]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error checking file: {str(e)}")],
                isError=True
            )
    
    # Tool 10: Get file info
    elif tool_name == "get_file_info":
        try:
            path = arguments.get("path")
            if not path:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: path is required")]
                )
            
            full_path = validate_path(path)
            
            if not full_path.exists():
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text=f"Error: {path} does not exist")],
                    isError=True
                )
            
            stat = full_path.stat()
            info = f"""File Information for: {path}
            
Type: {'Directory' if full_path.is_dir() else 'File'}
Size: {stat.st_size} bytes
Created: {datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')}
Modified: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}
Accessed: {datetime.fromtimestamp(stat.st_atime).strftime('%Y-%m-%d %H:%M:%S')}"""
            
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=info)]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error getting file info: {str(e)}")],
                isError=True
            )
    
    # Tool 11: Search files
    elif tool_name == "search_files":
        try:
            pattern = arguments.get("pattern")
            path = arguments.get("path", ".")
            
            if not pattern:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: pattern is required")]
                )
            
            full_path = validate_path(path)
            matches = []
            
            for item in full_path.rglob(pattern):
                relative = item.relative_to(WORKSPACE_DIR)
                icon = "📁" if item.is_dir() else "📄"
                matches.append(f"{icon} {relative}")
            
            result = "\n".join(matches) if matches else f"No files found matching pattern: {pattern}"
            
            return types.CallToolResult(
                content=[types.TextContent(
                    type="text",
                    text=f"Search results for '{pattern}' in {path}:\n\n{result}"
                )]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error searching files: {str(e)}")],
                isError=True
            )
    
    # Tool 12: Search content
    elif tool_name == "search_content":
        try:
            text = arguments.get("text")
            path = arguments.get("path", ".")
            
            if not text:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: text is required")]
                )
            
            full_path = validate_path(path)
            matches = []
            
            for item in full_path.rglob("*"):
                if item.is_file():
                    try:
                        content = item.read_text(encoding='utf-8', errors='ignore')
                        if text.lower() in content.lower():
                            relative = item.relative_to(WORKSPACE_DIR)
                            # Count occurrences
                            count = content.lower().count(text.lower())
                            matches.append(f"📄 {relative} ({count} occurrence{'s' if count > 1 else ''})")
                    except:
                        # Skip binary files or files with encoding issues
                        pass
            
            result = "\n".join(matches) if matches else f"No files found containing: {text}"
            
            return types.CallToolResult(
                content=[types.TextContent(
                    type="text",
                    text=f"Files containing '{text}' in {path}:\n\n{result}"
                )]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error searching content: {str(e)}")],
                isError=True
            )
    
    # Tool 13: Append file
    elif tool_name == "append_file":
        try:
            path = arguments.get("path")
            content = arguments.get("content")
            
            if not path:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: path is required")]
                )
            if content is None:
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text="Error: content is required")]
                )
            
            full_path = validate_path(path)
            
            # Append to file
            with open(full_path, 'a', encoding='utf-8') as f:
                f.write(content)
            
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Successfully appended content to {path}")]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error appending to file: {str(e)}")],
                isError=True
            )
    
    # Tool 14: List directory tree
    elif tool_name == "list_directory_tree":
        try:
            path = arguments.get("path", ".")
            max_depth = arguments.get("max_depth", 3)
            
            full_path = validate_path(path)
            
            def build_tree(current_path: Path, prefix: str = "", current_depth: int = 0) -> list[str]:
                if current_depth >= max_depth:
                    return []
                
                lines = []
                try:
                    items = sorted(current_path.iterdir(), key=lambda x: (not x.is_dir(), x.name))
                    for i, item in enumerate(items):
                        is_last = i == len(items) - 1
                        connector = "└── " if is_last else "├── "
                        icon = "📁" if item.is_dir() else "📄"
                        lines.append(f"{prefix}{connector}{icon} {item.name}")
                        
                        if item.is_dir():
                            extension = "    " if is_last else "│   "
                            lines.extend(build_tree(item, prefix + extension, current_depth + 1))
                except PermissionError:
                    pass
                
                return lines
            
            tree_lines = [f"📁 {path}"]
            tree_lines.extend(build_tree(full_path))
            
            return types.CallToolResult(
                content=[types.TextContent(
                    type="text",
                    text="\n".join(tree_lines)
                )]
            )
        except Exception as e:
            return types.CallToolResult(
                content=[types.TextContent(type="text", text=f"Error listing directory tree: {str(e)}")],
                isError=True
            )
    
    else:
        return types.CallToolResult(
            content=[
                types.TextContent(
                    type="text",
                    text=f"Unknown tool: {tool_name}"
                )
            ],
            isError=True
        )


# Create the MCP server with handlers
server = Server(
    name="simple-filesystem-server",
    on_list_tools=handle_list_tools,
    on_call_tool=handle_call_tool
)


# Main function to start the server
async def main():
    """Main function to start the server"""
    print(f"Simple Filesystem MCP Server starting...", file=sys.stderr)
    print(f"Workspace directory: {WORKSPACE_DIR}", file=sys.stderr)
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )
    
    print("Server stopped", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
