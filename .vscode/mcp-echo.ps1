$ErrorActionPreference = "Stop"

function Send-JsonRpcResponse {
    param(
        [Parameter(Mandatory = $true)]
        [object]$Response
    )

    $json = $Response | ConvertTo-Json -Depth 20 -Compress
    [Console]::Out.WriteLine($json)
    [Console]::Out.Flush()
}

function Send-JsonRpcError {
    param(
        [object]$Id,
        [int]$Code,
        [string]$Message
    )

    Send-JsonRpcResponse @{
        jsonrpc = "2.0"
        id      = $Id
        error   = @{
            code    = $Code
            message = $Message
        }
    }
}

while ($null -ne ($line = [Console]::In.ReadLine())) {
    if ([string]::IsNullOrWhiteSpace($line)) {
        continue
    }

    $request = $null

    try {
        $request = $line | ConvertFrom-Json
        $id = $request.id

        switch ($request.method) {
            "initialize" {
                Send-JsonRpcResponse @{
                    jsonrpc = "2.0"
                    id      = $id
                    result  = @{
                        protocolVersion = "2024-11-05"
                        capabilities    = @{
                            tools = @{
                                listChanged = $false
                            }
                        }
                        serverInfo      = @{
                            name    = "echo-windows"
                            version = "1.0.0"
                        }
                    }
                }
            }
            "notifications/initialized" {
                continue
            }
            "ping" {
                Send-JsonRpcResponse @{
                    jsonrpc = "2.0"
                    id      = $id
                    result  = @{}
                }
            }
            "tools/list" {
                Send-JsonRpcResponse @{
                    jsonrpc = "2.0"
                    id      = $id
                    result  = @{
                        tools = @(
                            @{
                                name        = "echo"
                                description = "Returns the supplied message."
                                inputSchema = @{
                                    type       = "object"
                                    properties = @{
                                        message = @{
                                            type        = "string"
                                            description = "The message to return."
                                        }
                                    }
                                    required   = @("message")
                                }
                            }
                        )
                    }
                }
            }
            "tools/call" {
                if ($request.params.name -ne "echo") {
                    Send-JsonRpcError -Id $id -Code -32602 -Message "Unknown tool: $($request.params.name)"
                    continue
                }

                $message = $request.params.arguments.message
                if ($null -eq $message -or $message -isnot [string]) {
                    Send-JsonRpcError -Id $id -Code -32602 -Message "The echo tool requires a string argument named 'message'."
                    continue
                }

                Send-JsonRpcResponse @{
                    jsonrpc = "2.0"
                    id      = $id
                    result  = @{
                        content = @(
                            @{
                                type = "text"
                                text = $message
                            }
                        )
                    }
                }
            }
            default {
                if ($null -ne $id) {
                    Send-JsonRpcError -Id $id -Code -32601 -Message "Method not found: $($request.method)"
                }
            }
        }
    }
    catch {
        $errorId = if ($null -ne $request) { $request.id } else { $null }
        Send-JsonRpcError -Id $errorId -Code -32603 -Message $_.Exception.Message
    }
}
