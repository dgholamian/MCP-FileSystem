"""
Demo script to show how the MCP server works
This simulates what Claude Desktop does when you ask it to interact with files
"""
import os
from pathlib import Path

# Workspace directory
WORKSPACE_DIR = Path(r"c:\Users\dghol\Desktop\MCP\test-workspace")

def demo():
    print("=" * 60)
    print("🎯 MCP Server Demo - Simulating Claude Desktop")
    print("=" * 60)
    print(f"\nWorkspace: {WORKSPACE_DIR}\n")
    
    # Demo 1: List files
    print("📋 Demo 1: Listing files")
    print("-" * 60)
    print("You ask Claude: 'List the files in my workspace'\n")
    
    print("Claude calls tool: list_files({'path': '.'})")
    files = list(WORKSPACE_DIR.iterdir())
    file_list = "\n".join([f"{'📁' if f.is_dir() else '📄'} {f.name}" for f in files])
    print(f"Server response:\nFiles in .:\n\n{file_list}\n")
    
    # Demo 2: Read a file
    print("\n📖 Demo 2: Reading a file")
    print("-" * 60)
    print("You ask Claude: 'Read sample.txt'\n")
    
    sample_file = WORKSPACE_DIR / "sample.txt"
    if sample_file.exists():
        content = sample_file.read_text()
        print("Claude calls tool: read_file({'path': 'sample.txt'})")
        print(f"Server response:\nFile: sample.txt\n\n{content}\n")
    
    # Demo 3: Create a new file
    print("\n✍️ Demo 3: Creating a new file")
    print("-" * 60)
    print("You ask Claude: 'Create hello.txt with greeting message'\n")
    
    content = "Hello from MCP!\nThis file was created by the MCP server.\nPretty cool, right?"
    hello_file = WORKSPACE_DIR / "hello.txt"
    hello_file.write_text(content)
    print(f"Claude calls tool: write_file({{'path': 'hello.txt', 'content': '...'}})")
    print(f"Server response:\nSuccessfully wrote to hello.txt\n")
    
    # Verify it was created
    print("Verifying the file exists:")
    files = list(WORKSPACE_DIR.iterdir())
    file_list = "\n".join([f"{'📁' if f.is_dir() else '📄'} {f.name}" for f in files])
    print(f"Files in .:\n\n{file_list}\n")
    
    # Demo 4: Complex workflow
    print("\n🔄 Demo 4: Complex workflow")
    print("-" * 60)
    print("You ask Claude: 'Read hello.txt and create a backup'\n")
    
    # Step 1: Read the file
    content = hello_file.read_text()
    print("Step 1: Claude reads hello.txt")
    
    # Step 2: Write backup
    backup_file = WORKSPACE_DIR / "hello_backup.txt"
    backup_file.write_text(content)
    print("Step 2: Claude creates hello_backup.txt")
    print(f"Result: Successfully wrote to hello_backup.txt\n")
    
    # Show final state
    print("\n📊 Final workspace state:")
    print("-" * 60)
    files = list(WORKSPACE_DIR.iterdir())
    file_list = "\n".join([f"{'📁' if f.is_dir() else '📄'} {f.name}" for f in files])
    print(f"Files in .:\n\n{file_list}")
    
    print("\n" + "=" * 60)
    print("✅ Demo complete!")
    print("=" * 60)
    print("\nThis is what happens when you use the MCP server with Claude!")
    print("Claude can call these tools to interact with your files.\n")

if __name__ == "__main__":
    demo()
