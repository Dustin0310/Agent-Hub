<template>
  <div class="relative min-h-full">
    <!-- Header -->
    <header class="pt-12 pb-8 px-12">
      <p class="text-overline text-text-tertiary tracking-widest mb-2">SETTINGS</p>
      <h1 class="font-display text-display text-text-primary">Configuration</h1>
    </header>

    <!-- Primary Tabs -->
    <div class="px-12 mb-2">
      <div class="flex gap-1 border-b border-subtle">
        <button
          v-for="tab in primaryTabs"
          :key="tab.key"
          class="px-5 py-3 text-caption tracking-wide transition-all duration-150 border-b-2 -mb-px"
          :class="activePrimary === tab.key
            ? 'border-accent text-accent'
            : 'border-transparent text-text-tertiary hover:text-text-secondary'"
          @click="activePrimary = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <!-- Model Config Sub-tabs -->
    <div v-if="activePrimary === 'model'" class="px-12 mb-6">
      <div class="flex gap-4 mt-4">
        <button
          v-for="sub in modelSubTabs"
          :key="sub.key"
          class="px-4 py-2 rounded-sharp text-caption transition-all duration-150"
          :class="activeModelSub === sub.key
            ? 'bg-accent/20 text-accent border border-accent/50'
            : 'bg-base-elevated text-text-tertiary border border-transparent hover:text-text-secondary'"
          @click="activeModelSub = sub.key"
        >
          {{ sub.label }}
        </button>
      </div>
    </div>

    <!-- API Management Sub-tabs -->
    <div v-if="activePrimary === 'api'" class="px-12 mb-6">
      <div class="flex gap-4 mt-4">
        <button
          v-for="sub in apiSubTabs"
          :key="sub.key"
          class="px-4 py-2 rounded-sharp text-caption transition-all duration-150"
          :class="activeApiSub === sub.key
            ? 'bg-accent/20 text-accent border border-accent/50'
            : 'bg-base-elevated text-text-tertiary border border-transparent hover:text-text-secondary'"
          @click="activeApiSub = sub.key"
        >
          {{ sub.label }}
        </button>
      </div>
    </div>

    <!-- ── Chat Models Tab ── -->
    <section v-if="activePrimary === 'model' && activeModelSub === 'chat'" class="px-12 pb-12">
      <div class="flex items-center justify-between mb-6">
        <p class="text-body text-text-secondary">LLM provider keys used by agents to call AI models</p>
        <button class="btn-gold" @click="openModal('chat')">+ Add Chat Model</button>
      </div>

      <div v-if="apiKeyStore.loading" class="text-center py-20">
        <p class="text-text-secondary text-body">Loading...</p>
      </div>

      <div v-else-if="apiKeyStore.chatKeys.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body mb-2">No chat models configured</p>
        <p class="text-text-tertiary text-caption">Add an API key to start using agents</p>
      </div>

      <div v-else class="bg-base-surface border-subtle rounded-card overflow-hidden">
        <div
          v-for="(key, index) in apiKeyStore.chatKeys"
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
            <button
              class="p-2 text-text-tertiary hover:text-accent transition-colors disabled:opacity-50"
              :disabled="testingKeyId === key.id"
              @click="handleTestKey(key.id)"
              title="测试连通性"
            >
              <Loader2 v-if="testingKeyId === key.id" :size="16" class="animate-spin" />
              <Wifi v-else :size="16" />
            </button>
            <button class="p-2 text-text-tertiary hover:text-error transition-colors" @click="handleDeleteKey(key.id)">
              <Trash2 :size="16" />
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- ── Embedding Models Tab ── -->
    <section v-if="activePrimary === 'model' && activeModelSub === 'embedding'" class="px-12 pb-12">
      <div class="flex items-center justify-between mb-6">
        <p class="text-body text-text-secondary">Embedding model keys used by knowledge bases for vector generation</p>
        <button class="btn-gold" @click="openModal('embedding')">+ Add Embedding Model</button>
      </div>

      <div v-if="apiKeyStore.loading" class="text-center py-20">
        <p class="text-text-secondary text-body">Loading...</p>
      </div>

      <div v-else-if="apiKeyStore.embeddingKeys.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body mb-2">No embedding models configured</p>
        <p class="text-text-tertiary text-caption">Add an embedding model to enable knowledge base vectorization</p>
      </div>

      <div v-else class="bg-base-surface border-subtle rounded-card overflow-hidden">
        <div
          v-for="(key, index) in apiKeyStore.embeddingKeys"
          :key="key.id"
          class="flex items-center px-6 py-4 transition-colors duration-150 ease-default hover:bg-base-hover"
          :class="{ 'border-t border-subtle': index > 0 }"
        >
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-3">
              <Layers :size="16" class="text-accent shrink-0" />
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
            <button
              class="p-2 text-text-tertiary hover:text-accent transition-colors disabled:opacity-50"
              :disabled="testingKeyId === key.id"
              @click="handleTestKey(key.id)"
              title="测试连通性"
            >
              <Loader2 v-if="testingKeyId === key.id" :size="16" class="animate-spin" />
              <Wifi v-else :size="16" />
            </button>
            <button class="p-2 text-text-tertiary hover:text-error transition-colors" @click="handleDeleteKey(key.id)">
              <Trash2 :size="16" />
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- ── Access Tokens Tab ── -->
    <section v-if="activePrimary === 'api' && activeApiSub === 'tokens'" class="px-12 pb-12">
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

    <!-- ── API Docs Tab ── -->
    <section v-if="activePrimary === 'api' && activeApiSub === 'docs'" class="px-12 pb-12">
      <div class="max-w-3xl">
        <ApiDocs />
      </div>
    </section>

    <!-- Model Key Modal (shared for chat & embedding) -->
    <Modal :show="showKeyModal" @close="showKeyModal = false">
      <div class="p-8">
        <h2 class="font-display text-h2 text-text-primary mb-6">{{ modalKeyType === 'chat' ? 'Add Chat Model' : 'Add Embedding Model' }}</h2>
        <div class="space-y-5">
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">NAME</label>
            <input v-model="keyForm.name" type="text" class="input-luxury w-full" placeholder="e.g. OpenAI Production" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">PROVIDER</label>
            <select v-model="keyForm.provider" class="input-luxury w-full">
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
              <option value="custom">Custom (OpenAI-compatible)</option>
            </select>
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">API KEY</label>
            <div class="relative">
              <input v-model="keyForm.api_key" :type="showKeyValue ? 'text' : 'password'" class="input-luxury w-full pr-10" placeholder="sk-..." />
              <button class="absolute right-3 top-1/2 -translate-y-1/2 text-text-tertiary hover:text-text-primary transition-colors" @click="showKeyValue = !showKeyValue">
                <Eye v-if="!showKeyValue" :size="16" />
                <EyeOff v-else :size="16" />
              </button>
            </div>
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">BASE URL (optional)</label>
            <input v-model="keyForm.base_url" type="text" class="input-luxury w-full" placeholder="https://api.openai.com/v1" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">MODEL NAME</label>
            <input v-model="keyForm.model_name" type="text" class="input-luxury w-full" :placeholder="modalKeyType === 'embedding' ? 'text-embedding-3-small' : 'gpt-4o'" />
          </div>
        </div>
        <div class="flex items-center justify-end gap-3 mt-8 pt-6 border-t border-subtle">
          <button class="text-caption text-text-secondary hover:text-text-primary transition-colors" @click="showKeyModal = false">Cancel</button>
          <button class="btn-gold" @click="handleCreateKey">Add</button>
        </div>
      </div>
    </Modal>

    <!-- Token Modal -->
    <Modal :show="showTokenModal" @close="closeTokenModal">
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
import { KeyRound, Layers, Trash2, Eye, EyeOff, Shield, Ban, Copy, Check, Wifi, Loader2 } from "lucide-vue-next";
import { useApiKeysStore } from "@/stores/apiKeys";
import { useAccessTokensStore } from "@/stores/accessTokens";
import Modal from "@/components/common/Modal.vue";
import ApiDocs from "@/components/settings/ApiDocs.vue";

const apiKeyStore = useApiKeysStore();
const tokenStore = useAccessTokensStore();

// Tab state
const activePrimary = ref("model");
const primaryTabs = [
  { key: "model", label: "模型配置" },
  { key: "api", label: "API 管理" },
];
const activeModelSub = ref("chat");
const modelSubTabs = [
  { key: "chat", label: "对话模型" },
  { key: "embedding", label: "向量模型" },
];
const activeApiSub = ref("tokens");
const apiSubTabs = [
  { key: "tokens", label: "API Tokens" },
  { key: "docs", label: "API Docs" },
];

// Model Key Modal
const showKeyModal = ref(false);
const showKeyValue = ref(false);
const modalKeyType = ref<"chat" | "embedding">("chat");
const keyForm = reactive({ name: "", provider: "openai", api_key: "", base_url: "", model_name: "gpt-4o" });

function openModal(type: "chat" | "embedding") {
  modalKeyType.value = type;
  keyForm.name = "";
  keyForm.provider = "openai";
  keyForm.api_key = "";
  keyForm.base_url = "";
  keyForm.model_name = type === "embedding" ? "text-embedding-3-small" : "gpt-4o";
  showKeyModal.value = true;
}

async function handleCreateKey() {
  if (!keyForm.name || !keyForm.api_key || !keyForm.model_name) return;
  await apiKeyStore.createKey({
    name: keyForm.name,
    provider: keyForm.provider,
    api_key: keyForm.api_key,
    base_url: keyForm.base_url || undefined,
    model_name: keyForm.model_name,
    key_type: modalKeyType.value,
  });
  showKeyModal.value = false;
}

async function handleDeleteKey(id: number) {
  if (confirm("Delete this key?")) await apiKeyStore.deleteKey(id);
}

const testingKeyId = ref<number | null>(null);
async function handleTestKey(id: number) {
  testingKeyId.value = id;
  try {
    await apiKeyStore.testKey(id);
  } finally {
    testingKeyId.value = null;
  }
}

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
