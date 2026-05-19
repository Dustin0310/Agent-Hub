<template>
  <div class="relative min-h-full">
    <!-- Header -->
    <header class="pt-12 pb-8 px-12">
      <p class="text-overline text-text-tertiary tracking-widest mb-2">SETTINGS</p>
      <h1 class="font-display text-display text-text-primary">Configuration</h1>
    </header>

    <!-- Tabs -->
    <div class="px-12 mb-6">
      <div class="flex gap-1 border-b border-subtle">
        <button
          v-for="tab in tabs"
          :key="tab.key"
          class="px-5 py-3 text-caption tracking-wide transition-all duration-150 border-b-2 -mb-px"
          :class="activeTab === tab.key
            ? 'border-accent text-accent'
            : 'border-transparent text-text-tertiary hover:text-text-secondary'"
          @click="activeTab = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <!-- LLM Keys Tab -->
    <section v-if="activeTab === 'llm'" class="px-12 pb-12">
      <div class="flex items-center justify-between mb-6">
        <p class="text-body text-text-secondary">LLM provider keys used by agents to call AI models</p>
        <button class="btn-gold" @click="showLlmModal = true">+ Add LLM Key</button>
      </div>

      <div v-if="apiKeyStore.loading" class="text-center py-20">
        <p class="text-text-secondary text-body">Loading...</p>
      </div>

      <div v-else-if="apiKeyStore.keys.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body mb-2">No LLM keys configured</p>
        <p class="text-text-tertiary text-caption">Add an API key to start using agents</p>
      </div>

      <div v-else class="bg-base-surface border-subtle rounded-card overflow-hidden">
        <div
          v-for="(key, index) in apiKeyStore.keys"
          :key="key.id"
          class="flex items-center px-6 py-4 transition-colors duration-150 ease-default hover:bg-base-hover"
          :class="{ 'border-t border-subtle': index > 0 }"
        >
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-3">
              <KeyRound :size="16" class="text-accent shrink-0" />
              <h3 class="text-body text-text-primary font-medium truncate">{{ key.name }}</h3>
            </div>
          </div>
          <span class="px-3 py-1 rounded-sharp bg-base-elevated text-overline text-accent ml-4 shrink-0">{{ key.provider }}</span>
          <span class="text-caption text-text-secondary ml-6 shrink-0">{{ key.model_name }}</span>
          <span class="text-caption text-text-tertiary font-mono ml-6 shrink-0">{{ key.api_key }}</span>
          <div class="flex items-center gap-2 ml-6 shrink-0">
            <div class="w-1.5 h-1.5 rounded-full" :class="key.is_active ? 'bg-success' : 'bg-text-tertiary'" />
          </div>
          <div class="flex items-center gap-1 ml-4 shrink-0">
            <button class="p-2 text-text-tertiary hover:text-error transition-colors" @click="handleDeleteLlmKey(key.id)">
              <Trash2 :size="16" />
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Access Tokens Tab -->
    <section v-if="activeTab === 'tokens'" class="px-12 pb-12">
      <div class="flex items-center justify-between mb-6">
        <p class="text-body text-text-secondary">API tokens for external access to Agent Hub</p>
        <button class="btn-gold" @click="showTokenModal = true">+ Generate Token</button>
      </div>

      <div v-if="tokenStore.loading" class="text-center py-20">
        <p class="text-text-secondary text-body">Loading...</p>
      </div>

      <div v-else-if="tokenStore.tokens.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body mb-2">No API tokens yet</p>
        <p class="text-text-tertiary text-caption">Generate a token to access Agent Hub via API</p>
      </div>

      <div v-else class="bg-base-surface border-subtle rounded-card overflow-hidden">
        <div
          v-for="(tk, index) in tokenStore.tokens"
          :key="tk.id"
          class="flex items-center px-6 py-4 transition-colors duration-150 ease-default hover:bg-base-hover"
          :class="{ 'border-t border-subtle': index > 0 }"
        >
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-3">
              <Shield :size="16" class="text-accent shrink-0" />
              <div>
                <h3 class="text-body text-text-primary font-medium">{{ tk.name }}</h3>
                <p class="text-overline text-text-tertiary">{{ tk.token_prefix }}****</p>
              </div>
            </div>
          </div>
          <div class="flex items-center gap-2 ml-4 shrink-0">
            <span v-for="perm in tk.permissions.split(',')" :key="perm"
              class="px-2 py-0.5 rounded-sharp bg-base-elevated text-overline text-text-tertiary">
              {{ perm.trim() }}
            </span>
          </div>
          <div class="flex items-center gap-2 ml-6 shrink-0">
            <div class="w-1.5 h-1.5 rounded-full" :class="tk.is_active ? 'bg-success' : 'bg-text-tertiary'" />
            <span class="text-overline text-text-tertiary">{{ tk.is_active ? 'Active' : 'Revoked' }}</span>
          </div>
          <span class="text-overline text-text-tertiary ml-6 shrink-0">{{ formatDate(tk.last_used_at) }}</span>
          <div class="flex items-center gap-1 ml-4 shrink-0">
            <button v-if="tk.is_active" class="p-2 text-text-tertiary hover:text-warning transition-colors" @click="handleRevoke(tk.id)" title="Revoke">
              <Ban :size="16" />
            </button>
            <button class="p-2 text-text-tertiary hover:text-error transition-colors" @click="handleDeleteToken(tk.id)" title="Delete">
              <Trash2 :size="16" />
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- API Docs Tab -->
    <section v-if="activeTab === 'docs'" class="px-12 pb-12">
      <div class="max-w-3xl">
        <ApiDocs />
      </div>
    </section>

    <!-- LLM Key Modal -->
    <Modal :show="showLlmModal" @close="showLlmModal = false">
      <div class="p-8">
        <h2 class="font-display text-h2 text-text-primary mb-6">Add LLM Key</h2>
        <div class="space-y-5">
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">NAME</label>
            <input v-model="llmForm.name" type="text" class="input-luxury w-full" placeholder="e.g. OpenAI Production" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">PROVIDER</label>
            <select v-model="llmForm.provider" class="input-luxury w-full">
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
              <option value="custom">Custom (OpenAI-compatible)</option>
            </select>
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">API KEY</label>
            <div class="relative">
              <input v-model="llmForm.api_key" :type="showLlmKey ? 'text' : 'password'" class="input-luxury w-full pr-10" placeholder="sk-..." />
              <button class="absolute right-3 top-1/2 -translate-y-1/2 text-text-tertiary hover:text-text-primary transition-colors" @click="showLlmKey = !showLlmKey">
                <Eye v-if="!showLlmKey" :size="16" />
                <EyeOff v-else :size="16" />
              </button>
            </div>
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">BASE URL (optional)</label>
            <input v-model="llmForm.base_url" type="text" class="input-luxury w-full" placeholder="https://api.openai.com/v1" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">MODEL NAME</label>
            <input v-model="llmForm.model_name" type="text" class="input-luxury w-full" placeholder="gpt-4o" />
          </div>
        </div>
        <div class="flex items-center justify-end gap-3 mt-8 pt-6 border-t border-subtle">
          <button class="text-caption text-text-secondary hover:text-text-primary transition-colors" @click="showLlmModal = false">Cancel</button>
          <button class="btn-gold" @click="handleCreateLlmKey">Add Key</button>
        </div>
      </div>
    </Modal>

    <!-- Token Modal -->
    <Modal :show="showTokenModal" @close="showTokenModal = false">
      <div class="p-8">
        <h2 class="font-display text-h2 text-text-primary mb-6">Generate API Token</h2>
        <div class="space-y-5">
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">NAME</label>
            <input v-model="tokenForm.name" type="text" class="input-luxury w-full" placeholder="e.g. Production API" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">PERMISSIONS</label>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="perm in availablePerms"
                :key="perm"
                class="px-3 py-1.5 rounded-sharp text-caption transition-all duration-150"
                :class="tokenForm.permissions.includes(perm)
                  ? 'bg-accent/20 text-accent border border-accent/50'
                  : 'bg-base-elevated text-text-tertiary border border-transparent hover:text-text-secondary'"
                @click="togglePerm(perm)"
              >
                {{ perm }}
              </button>
            </div>
          </div>
        </div>

        <!-- Generated token display -->
        <div v-if="generatedToken" class="mt-6 p-4 rounded-card bg-accent/10 border border-accent/30">
          <p class="text-overline text-accent tracking-widest mb-2">YOUR API TOKEN (copy now, won't be shown again)</p>
          <div class="flex items-center gap-2">
            <code class="flex-1 text-caption text-text-primary font-mono bg-base-elevated rounded-sharp px-3 py-2 select-all break-all">{{ generatedToken }}</code>
            <button class="p-2 text-text-tertiary hover:text-accent transition-colors shrink-0" @click="copyToken">
              <Check v-if="copied" :size="16" class="text-success" />
              <Copy v-else :size="16" />
            </button>
          </div>
        </div>

        <div class="flex items-center justify-end gap-3 mt-8 pt-6 border-t border-subtle">
          <button class="text-caption text-text-secondary hover:text-text-primary transition-colors" @click="closeTokenModal">Close</button>
          <button v-if="!generatedToken" class="btn-gold" @click="handleCreateToken">Generate</button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from "vue";
import { KeyRound, Trash2, Eye, EyeOff, Shield, Ban, Copy, Check } from "lucide-vue-next";
import { useApiKeysStore } from "@/stores/apiKeys";
import { useAccessTokensStore } from "@/stores/accessTokens";
import Modal from "@/components/common/Modal.vue";
import ApiDocs from "@/components/settings/ApiDocs.vue";

const apiKeyStore = useApiKeysStore();
const tokenStore = useAccessTokensStore();

const activeTab = ref("llm");
const tabs = [
  { key: "llm", label: "LLM Keys" },
  { key: "tokens", label: "API Tokens" },
  { key: "docs", label: "API Docs" },
];

// LLM Key
const showLlmModal = ref(false);
const showLlmKey = ref(false);
const llmForm = reactive({ name: "", provider: "openai", api_key: "", base_url: "", model_name: "gpt-4o" });

// Access Token
const showTokenModal = ref(false);
const availablePerms = ["chat", "agents", "conversations"];
const tokenForm = reactive({ name: "", permissions: ["chat"] as string[] });
const generatedToken = ref("");
const copied = ref(false);

onMounted(() => {
  apiKeyStore.fetchKeys();
  tokenStore.fetchTokens();
});

// LLM Key handlers
async function handleCreateLlmKey() {
  if (!llmForm.name || !llmForm.api_key || !llmForm.model_name) return;
  await apiKeyStore.createKey({
    name: llmForm.name,
    provider: llmForm.provider,
    api_key: llmForm.api_key,
    base_url: llmForm.base_url || undefined,
    model_name: llmForm.model_name,
  });
  showLlmModal.value = false;
  Object.assign(llmForm, { name: "", provider: "openai", api_key: "", base_url: "", model_name: "gpt-4o" });
}

async function handleDeleteLlmKey(id: number) {
  if (confirm("Delete this LLM key?")) await apiKeyStore.deleteKey(id);
}

// Token handlers
function togglePerm(perm: string) {
  const idx = tokenForm.permissions.indexOf(perm);
  if (idx >= 0) tokenForm.permissions.splice(idx, 1);
  else tokenForm.permissions.push(perm);
}

async function handleCreateToken() {
  if (!tokenForm.name || tokenForm.permissions.length === 0) return;
  const result = await tokenStore.createToken({
    name: tokenForm.name,
    permissions: tokenForm.permissions.join(","),
  });
  if (result?.token) {
    generatedToken.value = result.token;
  }
}

function closeTokenModal() {
  showTokenModal.value = false;
  generatedToken.value = "";
  copied.value = false;
  tokenForm.name = "";
  tokenForm.permissions = ["chat"];
}

async function handleRevoke(id: number) {
  if (confirm("Revoke this token?")) await tokenStore.revokeToken(id);
}

async function handleDeleteToken(id: number) {
  if (confirm("Delete this token permanently?")) await tokenStore.deleteToken(id);
}

async function copyToken() {
  await navigator.clipboard.writeText(generatedToken.value);
  copied.value = true;
  setTimeout(() => { copied.value = false; }, 2000);
}

function formatDate(dateStr: string | null) {
  if (!dateStr) return "Never";
  const d = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - d.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  if (diffMins < 1) return "Just now";
  if (diffMins < 60) return `${diffMins}m ago`;
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours}h ago`;
  return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}
</script>
