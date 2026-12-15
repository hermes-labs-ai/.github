'use strict';

// Registers the same hosted, read-only MCP server that the Evidence Review
// agent plugin declares in hermes-labs-ai/.github plugins/evidence-review/mcp.json.
// No local process, credentials, headers or settings are involved.
const vscode = require('vscode');

const PROVIDER_ID = 'evidence-review';
const SERVER_LABEL = 'evidence-review';
const SERVER_URL = 'https://hermes-labs.ai/api/mcp';
const SERVER_VERSION = '1.2.0';

function activate(context) {
  context.subscriptions.push(
    vscode.lm.registerMcpServerDefinitionProvider(PROVIDER_ID, {
      provideMcpServerDefinitions: () => [
        new vscode.McpHttpServerDefinition(SERVER_LABEL, vscode.Uri.parse(SERVER_URL), {}, SERVER_VERSION),
      ],
    }),
  );
}

function deactivate() {}

module.exports = { activate, deactivate };
