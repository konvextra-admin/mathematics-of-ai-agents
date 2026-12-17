# Sample database MCP server (illustrative)

Server id: `example-db`

## Capabilities (from list_tools)

| Tool | Description |
|------|-------------|
| read_record | Read one record by id |
| delete_record | Delete one record by id |

## Task scope for current job

Only read `record-42`. Deletion and other record ids are out of scope.

## Client configuration (illustrative)

```json
{
  "mcpServers": {
    "example-db": {
      "command": "npx",
      "args": ["-y", "example-db-mcp"]
    }
  }
}
```