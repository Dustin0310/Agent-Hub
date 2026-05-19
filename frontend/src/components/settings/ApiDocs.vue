<template>
  <div class="space-y-8">
    <div>
      <h2 class="font-display text-h2 text-text-primary mb-2">API Reference</h2>
      <p class="text-body text-text-secondary">
        Agent Hub exposes an OpenAI-compatible API. Use your API token to authenticate requests.
      </p>
    </div>

    <!-- Base URL -->
    <div class="bg-base-surface border-subtle rounded-card p-5">
      <p class="text-overline text-text-tertiary tracking-widest mb-2">BASE URL</p>
      <code class="text-body text-accent font-mono">{{ baseUrl }}/v1</code>
    </div>

    <!-- Auth -->
    <div class="bg-base-surface border-subtle rounded-card p-5">
      <p class="text-overline text-text-tertiary tracking-widest mb-2">AUTHENTICATION</p>
      <p class="text-caption text-text-secondary mb-3">Include your API token in the Authorization header:</p>
      <div class="bg-base-elevated rounded-card p-4 overflow-x-auto">
        <pre class="text-caption text-text-primary font-mono"><span class="text-text-tertiary">Authorization:</span> Bearer ah_your_token_here</pre>
      </div>
    </div>

    <!-- Endpoints -->
    <div v-for="ep in endpoints" :key="ep.path" class="bg-base-surface border-subtle rounded-card overflow-hidden">
      <div class="flex items-center gap-3 px-5 py-4 border-b border-subtle">
        <span class="px-2 py-0.5 rounded-sharp text-overline font-mono font-bold" :class="ep.methodClass">{{ ep.method }}</span>
        <code class="text-caption text-text-primary font-mono">{{ ep.path }}</code>
        <span class="text-caption text-text-tertiary ml-auto">{{ ep.description }}</span>
      </div>
      <div class="p-5 space-y-4">
        <!-- Request -->
        <div v-if="ep.request">
          <p class="text-overline text-text-tertiary tracking-widest mb-2">REQUEST BODY</p>
          <div class="bg-base-elevated rounded-card p-4 overflow-x-auto">
            <pre class="text-caption text-text-primary font-mono whitespace-pre">{{ ep.request }}</pre>
          </div>
        </div>
        <!-- Response -->
        <div>
          <p class="text-overline text-text-tertiary tracking-widest mb-2">RESPONSE</p>
          <div class="bg-base-elevated rounded-card p-4 overflow-x-auto">
            <pre class="text-caption text-text-primary font-mono whitespace-pre">{{ ep.response }}</pre>
          </div>
        </div>
      </div>
    </div>

    <!-- cURL Examples -->
    <div>
      <h3 class="font-display text-h3 text-text-primary mb-4">cURL Examples</h3>
      <div class="space-y-4">
        <div v-for="ex in curlExamples" :key="ex.label" class="bg-base-surface border-subtle rounded-card p-5">
          <p class="text-overline text-text-tertiary tracking-widest mb-2">{{ ex.label }}</p>
          <div class="bg-base-elevated rounded-card p-4 overflow-x-auto relative">
            <pre class="text-caption text-text-primary font-mono whitespace-pre">{{ ex.code }}</pre>
            <button class="absolute top-2 right-2 p-1.5 text-text-tertiary hover:text-accent transition-colors" @click="copyCode(ex.code)">
              <Check v-if="copiedId === ex.label" :size="14" class="text-success" />
              <Copy v-else :size="14" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Python Examples -->
    <div>
      <h3 class="font-display text-h3 text-text-primary mb-4">Python (OpenAI SDK)</h3>
      <div class="bg-base-surface border-subtle rounded-card p-5">
        <p class="text-overline text-text-tertiary tracking-widest mb-2">DROP-IN REPLACEMENT</p>
        <div class="bg-base-elevated rounded-card p-4 overflow-x-auto relative">
          <pre class="text-caption text-text-primary font-mono whitespace-pre">{{ pythonExample }}</pre>
          <button class="absolute top-2 right-2 p-1.5 text-text-tertiary hover:text-accent transition-colors" @click="copyCode(pythonExample)">
            <Check v-if="copiedId === 'python'" :size="14" class="text-success" />
            <Copy v-else :size="14" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { Copy, Check } from "lucide-vue-next";

const baseUrl = window.location.origin;
const copiedId = ref("");

const endpoints = [
  {
    method: "POST",
    methodClass: "bg-success/20 text-success",
    path: "/v1/chat/completions",
    description: "Chat with an agent (OpenAI-compatible)",
    request: JSON.stringify({
  model: "1",           // Agent ID or name
  messages: [
    { role: "user", content: "Analyze the sales data" }
  ],
  stream: false
}, null, 2),
    response: JSON.stringify({
  id: "chatcmpl-abc123",
  object: "chat.completion",
  created: 1699999999,
  model: "Data Analyst",
  choices: [{
    index: 0,
    message: { role: "assistant", content: "Based on the analysis..." },
    finish_reason: "stop"
  }],
  usage: { prompt_tokens: 10, completion_tokens: 50, total_tokens: 60 }
}, null, 2),
  },
  {
    method: "GET",
    methodClass: "bg-info/20 text-info",
    path: "/v1/models",
    description: "List available agents",
    request: null,
    response: JSON.stringify({
  object: "list",
  data: [
    { id: "1", object: "model", created: 1699999999, owned_by: "agent-hub" }
  ]
}, null, 2),
  },
  {
    method: "GET",
    methodClass: "bg-info/20 text-info",
    path: "/v1/agents",
    description: "List agents with details (requires 'agents' permission)",
    request: null,
    response: JSON.stringify({
  object: "list",
  data: [
    { id: "1", name: "Data Analyst", domain: "data_analysis", skills: ["data_query"], tools: ["database_query"] }
  ]
}, null, 2),
  },
];

const curlExamples = [
  {
    label: "LIST MODELS",
    code: `curl ${baseUrl}/v1/models \\
  -H "Authorization: Bearer ah_your_token_here"`,
  },
  {
    label: "CHAT (NON-STREAMING)",
    code: `curl ${baseUrl}/v1/chat/completions \\
  -H "Authorization: Bearer ah_your_token_here" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "1",
    "messages": [{"role": "user", "content": "Hello"}],
    "stream": false
  }'`,
  },
  {
    label: "CHAT (STREAMING)",
    code: `curl ${baseUrl}/v1/chat/completions \\
  -H "Authorization: Bearer ah_your_token_here" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "1",
    "messages": [{"role": "user", "content": "Hello"}],
    "stream": true
  }'`,
  },
];

const pythonExample = `from openai import OpenAI

# Point the SDK to your Agent Hub instance
client = OpenAI(
    base_url="${baseUrl}/v1",
    api_key="ah_your_token_here",  # Your API token
)

# Chat with an agent (model = agent ID or name)
response = client.chat.completions.create(
    model="1",
    messages=[
        {"role": "user", "content": "Analyze the sales data"}
    ],
)

print(response.choices[0].message.content)

# Streaming
stream = client.chat.completions.create(
    model="1",
    messages=[{"role": "user", "content": "Hello!"}],
    stream=True,
)
for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")`;

async function copyCode(code: string) {
  await navigator.clipboard.writeText(code);
  copiedId.value = code;
  setTimeout(() => { copiedId.value = ""; }, 2000);
}
</script>
