<template>
  <div class="relative min-h-full">
    <header class="pt-12 pb-8 px-12">
      <p class="text-overline text-text-tertiary tracking-widest mb-2">{{ isEdit ? 'EDIT' : 'CREATE' }} AGENT</p>
      <h1 class="font-display text-display text-text-primary">{{ isEdit ? 'Edit Agent' : 'New Agent' }}</h1>
    </header>

    <div class="flex px-12 pb-12 gap-8">
      <!-- Step Indicator -->
      <div class="w-16 shrink-0">
        <div class="flex flex-col items-center gap-3">
          <div
            v-for="(step, i) in steps"
            :key="i"
            class="flex flex-col items-center"
          >
            <div
              class="w-8 h-8 rounded-full flex items-center justify-center text-caption transition-all duration-150"
              :class="[
                i < currentStep ? 'bg-accent/20 text-accent' : '',
                i === currentStep ? 'bg-accent text-base font-medium' : '',
                i > currentStep ? 'bg-base-elevated text-text-tertiary' : '',
              ]"
            >
              <Check v-if="i < currentStep" :size="14" />
              <span v-else>{{ i + 1 }}</span>
            </div>
            <div v-if="i < steps.length - 1" class="w-px h-6" :class="i < currentStep ? 'bg-accent/30' : 'bg-base-elevated'" />
          </div>
        </div>
      </div>

      <!-- Step Content -->
      <div class="flex-1 max-w-2xl">
        <!-- Step 1: Basic Info -->
        <div v-if="currentStep === 0">
          <h2 class="text-h2 text-text-primary mb-6">Basic Information</h2>
          <div class="space-y-5">
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">NAME</label>
              <input v-model="form.name" type="text" class="input-luxury w-full" placeholder="Agent name" />
            </div>
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">TEMPLATE</label>
              <select v-model="form.template_id" class="input-luxury w-full" @change="onTemplateChange">
                <option :value="0" disabled>Select a template</option>
                <option v-for="t in templateStore.templates" :key="t.id" :value="t.id">{{ t.name }}</option>
              </select>
            </div>
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">API KEY</label>
              <select v-model="form.api_key_id" class="input-luxury w-full">
                <option :value="null" disabled>Select an API key</option>
                <option v-for="k in apiKeyStore.keys" :key="k.id" :value="k.id">{{ k.name }} ({{ k.provider }})</option>
              </select>
              <p v-if="apiKeyStore.keys.length === 0" class="text-caption text-warning mt-2">
                No API keys available. <router-link to="/api-keys" class="text-accent hover:underline">Add one first</router-link>
              </p>
            </div>
          </div>
        </div>

        <!-- Step 2: Prompt -->
        <div v-if="currentStep === 1">
          <h2 class="text-h2 text-text-primary mb-6">Prompt Configuration</h2>
          <div v-if="selectedTemplate" class="space-y-5">
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">PRESET SYSTEM PROMPT</label>
              <div class="bg-base-elevated rounded-card p-4 max-h-40 overflow-y-auto">
                <p class="text-caption text-text-secondary whitespace-pre-wrap">{{ selectedTemplate.preset_system_prompt }}</p>
              </div>
            </div>
            <div class="border-t border-subtle pt-5">
              <label class="text-overline text-accent tracking-widest block mb-2">YOUR CUSTOM PROMPT</label>
              <textarea
                v-model="form.custom_prompt"
                class="input-luxury w-full min-h-[120px] resize-y"
                placeholder="Add custom instructions that will be appended to the system prompt..."
              />
            </div>
          </div>
          <p v-else class="text-body text-text-secondary">Select a template first to configure prompts.</p>
        </div>

        <!-- Step 3: Capabilities -->
        <div v-if="currentStep === 2">
          <h2 class="text-h2 text-text-primary mb-6">Capability Configuration</h2>
          <div v-if="selectedTemplate" class="space-y-8">
            <!-- Skills -->
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-4">SKILLS</label>
              <div class="space-y-3">
                <div
                  v-for="skill in selectedTemplate.available_skills || []"
                  :key="skill.id"
                  class="flex items-center justify-between bg-base-surface border-subtle rounded-card px-5 py-3"
                >
                  <div>
                    <p class="text-body text-text-primary">{{ skill.name }}</p>
                    <p class="text-overline text-text-tertiary mt-0.5">{{ skill.description }}</p>
                  </div>
                  <button
                    class="w-10 h-5 rounded-full transition-all duration-150"
                    :class="form.enabled_skills.includes(skill.id) ? 'bg-accent' : 'bg-base-elevated'"
                    @click="toggleSkill(skill.id)"
                  >
                    <div
                      class="w-4 h-4 rounded-full bg-white transition-all duration-150"
                      :class="form.enabled_skills.includes(skill.id) ? 'translate-x-5' : 'translate-x-0.5'"
                    />
                  </button>
                </div>
              </div>
            </div>

            <!-- Tools -->
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-4">TOOLS</label>
              <div class="space-y-3">
                <div
                  v-for="tool in selectedTemplate.available_tools || []"
                  :key="tool.id"
                  class="flex items-center justify-between bg-base-surface border-subtle rounded-card px-5 py-3"
                >
                  <div>
                    <p class="text-body text-text-primary">{{ tool.name }}</p>
                    <p class="text-overline text-text-tertiary mt-0.5">{{ tool.description }}</p>
                  </div>
                  <button
                    class="w-10 h-5 rounded-full transition-all duration-150"
                    :class="form.enabled_tools.includes(tool.id) ? 'bg-accent' : 'bg-base-elevated'"
                    @click="toggleTool(tool.id)"
                  >
                    <div
                      class="w-4 h-4 rounded-full bg-white transition-all duration-150"
                      :class="form.enabled_tools.includes(tool.id) ? 'translate-x-5' : 'translate-x-0.5'"
                    />
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Step 4: Resources (Coming Soon) -->
        <div v-if="currentStep === 3">
          <h2 class="text-h2 text-text-primary mb-6">Linked Resources</h2>
          <div class="space-y-5">
            <div
              v-for="resource in resources"
              :key="resource.name"
              class="bg-base-surface border-subtle rounded-card p-5 flex items-center justify-between"
            >
              <div>
                <p class="text-body text-text-primary">{{ resource.name }}</p>
                <p class="text-overline text-text-tertiary mt-1">{{ resource.description }}</p>
              </div>
              <span class="px-3 py-1 rounded-sharp bg-base-elevated text-overline text-text-tertiary">Coming Soon</span>
            </div>
          </div>
        </div>

        <!-- Navigation -->
        <div class="flex items-center justify-between mt-10 pt-6 border-t border-subtle">
          <button
            v-if="currentStep > 0"
            class="text-caption text-text-secondary hover:text-text-primary transition-colors"
            @click="currentStep--"
          >
            ← Back
          </button>
          <div v-else />
          <div class="flex items-center gap-3">
            <button v-if="currentStep < 3" class="btn-gold" @click="currentStep++">
              Next Step
            </button>
            <button v-else class="btn-gold" @click="handleSubmit">
              {{ isEdit ? 'Update Agent' : 'Create Agent' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { Check } from "lucide-vue-next";
import { useAgentTemplatesStore } from "@/stores/agentTemplates";
import { useApiKeysStore } from "@/stores/apiKeys";
import { useAgentsStore } from "@/stores/agents";

const route = useRoute();
const router = useRouter();
const templateStore = useAgentTemplatesStore();
const apiKeyStore = useApiKeysStore();
const agentsStore = useAgentsStore();

const isEdit = computed(() => route.name === "AgentEdit");
const currentStep = ref(0);
const steps = ["Basic", "Prompt", "Capabilities", "Resources"];

const form = ref({
  name: "",
  template_id: 0 as number,
  api_key_id: null as number | null,
  custom_prompt: "",
  enabled_skills: [] as string[],
  enabled_tools: [] as string[],
});

const resources = [
  { name: "Knowledge Base", description: "RAG-powered knowledge retrieval" },
  { name: "Database", description: "Queryable databases for the agent" },
  { name: "Business Knowledge", description: "Domain-specific business rules" },
  { name: "Semantic Model", description: "Metric definitions and calculations" },
];

const selectedTemplate = computed(() =>
  templateStore.templates.find((t) => t.id === form.value.template_id)
);

async function initFromRoute() {
  // Reset form for create mode
  if (!isEdit.value) {
    form.value = {
      name: "",
      template_id: 0,
      api_key_id: null,
      custom_prompt: "",
      enabled_skills: [],
      enabled_tools: [],
    };
    currentStep.value = 0;
  }

  await Promise.all([
    templateStore.fetchTemplates(),
    apiKeyStore.fetchKeys(),
    agentsStore.fetchAgents(),
  ]);

  if (isEdit.value && route.params.id) {
    const agent = agentsStore.agents.find((a) => a.id === Number(route.params.id));
    if (agent) {
      form.value = {
        name: agent.name,
        template_id: agent.template_id,
        api_key_id: agent.api_key_id,
        custom_prompt: agent.custom_prompt || "",
        enabled_skills: agent.enabled_skills || [],
        enabled_tools: agent.enabled_tools || [],
      };
    }
  }

  // Pre-select template from query param
  applyTemplateQuery();
}

function applyTemplateQuery() {
  const templateId = route.query.templateId;
  if (templateId) {
    form.value.template_id = Number(templateId);
    const tmpl = templateStore.templates.find((t) => t.id === Number(templateId));
    if (tmpl) {
      if (!form.value.name) {
        form.value.name = tmpl.name + " Agent";
      }
      form.value.enabled_skills = tmpl.available_skills?.map((s) => s.id) || [];
      form.value.enabled_tools = tmpl.available_tools?.map((t) => t.id) || [];
    }
  }
}

onMounted(initFromRoute);

// Re-init when route changes (e.g. navigating from Templates page)
watch(() => route.fullPath, () => {
  if (route.name === "AgentCreate" || route.name === "AgentEdit") {
    initFromRoute();
  }
});

function onTemplateChange() {
  if (selectedTemplate.value) {
    form.value.enabled_skills = selectedTemplate.value.available_skills?.map((s) => s.id) || [];
    form.value.enabled_tools = selectedTemplate.value.available_tools?.map((t) => t.id) || [];
  }
}

function toggleSkill(id: string) {
  const idx = form.value.enabled_skills.indexOf(id);
  if (idx >= 0) form.value.enabled_skills.splice(idx, 1);
  else form.value.enabled_skills.push(id);
}

function toggleTool(id: string) {
  const idx = form.value.enabled_tools.indexOf(id);
  if (idx >= 0) form.value.enabled_tools.splice(idx, 1);
  else form.value.enabled_tools.push(id);
}

async function handleSubmit() {
  if (!form.value.name || !form.value.template_id) return;
  if (!form.value.api_key_id) return;

  if (isEdit.value && route.params.id) {
    await agentsStore.updateAgent(Number(route.params.id), form.value);
  } else {
    const agent = await agentsStore.createAgent(form.value);
    if (agent) {
      router.push(`/chat/${agent.id}`);
      return;
    }
  }
  router.push("/agents");
}
</script>
