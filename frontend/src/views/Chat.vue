<template>
  <div class="flex h-full">
    <!-- Left Sidebar -->
    <ChatSidebar
      :agent-id="agentId"
      :conversations="chatStore.conversations"
      :active-id="activeConversationId"
      @new-chat="handleNewChat"
      @select="handleSelectConversation"
      @delete="handleDeleteConversation"
    />

    <!-- Main Chat Area -->
    <div class="flex-1 flex flex-col min-w-0">
      <!-- Messages -->
      <div ref="messagesContainer" class="flex-1 overflow-y-auto px-8 py-6">
        <div v-if="chatStore.messages.length === 0 && !chatStore.streaming" class="flex items-center justify-center h-full">
          <div class="text-center">
            <div class="w-12 h-12 rounded-full bg-accent/10 flex items-center justify-center mx-auto mb-4">
              <Bot :size="24" class="text-accent" />
            </div>
            <h2 class="font-display text-h2 text-text-primary mb-2">Start a Conversation</h2>
            <p class="text-body text-text-secondary">Send a message to begin chatting with your agent</p>
          </div>
        </div>

        <div v-else class="max-w-3xl mx-auto space-y-6">
          <ChatMessage
            v-for="msg in chatStore.messages"
            :key="msg.id"
            :message="msg"
          />
          <!-- Stream steps (stages & tool calls) -->
          <div v-if="chatStore.streaming && chatStore.streamSteps.length > 0" class="space-y-1.5">
            <template v-for="(step, idx) in chatStore.streamSteps" :key="idx">
              <!-- Stage step -->
              <div v-if="step.type === 'stage'" class="flex items-center gap-2">
                <div
                  class="w-1.5 h-1.5 rounded-full"
                  :class="idx === chatStore.streamSteps.length - 1 && !chatStore.streamingContent ? 'bg-accent animate-pulse' : 'bg-accent/40'"
                />
                <span
                  class="text-caption"
                  :class="idx === chatStore.streamSteps.length - 1 && !chatStore.streamingContent ? 'text-accent' : 'text-text-tertiary'"
                >{{ step.label }}</span>
              </div>
              <!-- Tool call step -->
              <div v-else-if="step.type === 'tool_call'" class="flex items-center gap-2 pl-4">
                <Zap :size="12" class="text-accent/60 shrink-0" />
                <span class="text-caption text-text-secondary">
                  调用工具: <span class="text-accent/80 font-medium">{{ step.toolName }}</span>
                </span>
              </div>
              <!-- Tool result step -->
              <div v-else-if="step.type === 'tool_result'" class="flex items-center gap-2 pl-4">
                <CheckCircle :size="12" class="text-green-500/60 shrink-0" />
                <span class="text-caption text-text-tertiary">
                  工具结果: <span class="text-text-secondary">{{ step.toolName }}</span>
                </span>
              </div>
            </template>
          </div>
          <!-- Streaming message with blinking cursor -->
          <ChatMessage
            v-if="chatStore.streamingMessage"
            :message="chatStore.streamingMessage"
            :streaming="true"
          />
          <!-- Thinking indicator (when streaming started but no content and no steps yet) -->
          <div v-if="chatStore.streaming && !chatStore.streamingContent && chatStore.streamSteps.length === 0" class="flex items-center gap-2 text-text-tertiary">
            <div class="w-1.5 h-1.5 rounded-full bg-accent animate-pulse" />
            <span class="text-caption">思考中...</span>
          </div>
          <!-- Error display -->
          <div v-if="chatStore.streamingError" class="px-4 py-3 bg-error/10 border border-error/20 rounded-card">
            <div class="flex items-start gap-2">
              <AlertCircle :size="16" class="text-error shrink-0 mt-0.5" />
              <div>
                <p class="text-caption text-error font-medium">{{ chatStore.streamingError }}</p>
                <p v-if="chatStore.streamingError.includes('API Key')" class="text-caption text-text-tertiary mt-1">
                  请前往 <router-link to="/api-keys" class="text-accent hover:underline">模型配置</router-link> 检查并测试密钥
                </p>
                <p v-else-if="chatStore.streamingError.includes('模型')" class="text-caption text-text-tertiary mt-1">
                  请前往 <router-link to="/api-keys" class="text-accent hover:underline">模型配置</router-link> 修改模型名称
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Input -->
      <ChatInput
        :disabled="chatStore.streaming"
        :is-streaming="chatStore.streaming"
        @send="handleSend"
        @stop="handleStop"
      />
    </div>

    <!-- Right Panel (collapsed by default) -->
    <Transition name="slide-right">
      <div v-if="showRightPanel" class="w-[280px] border-l border-subtle bg-base-surface overflow-y-auto">
        <div class="p-6">
          <div class="flex items-center justify-between mb-6">
            <p class="text-overline text-text-tertiary tracking-widest">AGENT CONFIG</p>
            <button class="text-text-tertiary hover:text-text-primary" @click="showRightPanel = false">
              <X :size="16" />
            </button>
          </div>
          <div v-if="currentAgent" class="space-y-5">
            <div>
              <p class="text-overline text-text-tertiary mb-1">NAME</p>
              <p class="text-body text-text-primary">{{ currentAgent.name }}</p>
            </div>
            <div>
              <p class="text-overline text-text-tertiary mb-1">TEMPLATE</p>
              <p class="text-caption text-text-secondary">{{ currentAgent.template?.name }}</p>
            </div>
            <div v-if="currentAgent.custom_prompt">
              <p class="text-overline text-text-tertiary mb-1">CUSTOM PROMPT</p>
              <p class="text-caption text-text-secondary line-clamp-4">{{ currentAgent.custom_prompt }}</p>
            </div>
            <div v-if="currentAgent.enabled_skills?.length">
              <p class="text-overline text-text-tertiary mb-1">SKILLS</p>
              <div class="flex flex-wrap gap-1">
                <span v-for="s in currentAgent.enabled_skills" :key="s" class="px-2 py-0.5 rounded-sharp bg-base-elevated text-overline text-text-secondary">{{ s }}</span>
              </div>
            </div>
            <div v-if="currentAgent.enabled_tools?.length">
              <p class="text-overline text-text-tertiary mb-1">TOOLS</p>
              <div class="flex flex-wrap gap-1">
                <span v-for="t in currentAgent.enabled_tools" :key="t" class="px-2 py-0.5 rounded-sharp bg-base-elevated text-overline text-text-secondary">{{ t }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Transition>

    <!-- Toggle Right Panel Button -->
    <button
      v-if="!showRightPanel"
      class="fixed right-4 top-1/2 -translate-y-1/2 z-30 p-2 bg-base-surface border-subtle rounded-card text-text-tertiary hover:text-accent transition-colors"
      @click="showRightPanel = true"
    >
      <PanelRight :size="16" />
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from "vue";
import { useRoute } from "vue-router";
import { Bot, X, PanelRight, Zap, CheckCircle, AlertCircle } from "lucide-vue-next";
import { useChatStore } from "@/stores/chat";
import { useAgentsStore } from "@/stores/agents";
import ChatSidebar from "@/components/chat/ChatSidebar.vue";
import ChatMessage from "@/components/chat/ChatMessage.vue";
import ChatInput from "@/components/chat/ChatInput.vue";

const route = useRoute();
const chatStore = useChatStore();
const agentsStore = useAgentsStore();

const agentId = computed(() => Number(route.params.agentId));
const activeConversationId = ref<number | null>(null);
const showRightPanel = ref(false);
const messagesContainer = ref<HTMLElement | null>(null);

const currentAgent = computed(() =>
  agentsStore.agents.find((a) => a.id === agentId.value)
);

onMounted(async () => {
  console.log("[Chat] onMounted, agentId:", agentId.value, "streaming:", chatStore.streaming);
  await agentsStore.fetchAgents();
  await chatStore.fetchConversations(agentId.value);
  if (chatStore.conversations.length > 0) {
    activeConversationId.value = chatStore.conversations[0].id;
    await chatStore.fetchMessages(chatStore.conversations[0].id);
  }
});

onBeforeUnmount(() => {
  console.log("[Chat] onBeforeUnmount, streaming:", chatStore.streaming, "abortController:", !!chatStore.abortController);
  chatStore.reset();
});

async function handleNewChat() {
  const conv = await chatStore.createConversation(agentId.value);
  if (conv) {
    activeConversationId.value = conv.id;
    chatStore.messages = [];
  }
}

async function handleSelectConversation(id: number) {
  activeConversationId.value = id;
  await chatStore.fetchMessages(id);
}

async function handleDeleteConversation(id: number) {
  await chatStore.deleteConversation(id);
  if (activeConversationId.value === id) {
    activeConversationId.value = chatStore.conversations[0]?.id || null;
    if (activeConversationId.value) {
      await chatStore.fetchMessages(activeConversationId.value);
    } else {
      chatStore.messages = [];
    }
  }
}

async function handleSend(content: string) {
  if (!activeConversationId.value) {
    const conv = await chatStore.createConversation(agentId.value);
    if (conv) {
      activeConversationId.value = conv.id;
    }
  }
  if (activeConversationId.value) {
    await chatStore.sendMessage(activeConversationId.value, content);
    await nextTick();
    scrollToBottom();
  }
}

function handleStop() {
  chatStore.stopStreaming();
}

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
  }
}

// Auto-scroll during streaming
watch(
  () => chatStore.streamingContent,
  () => nextTick(scrollToBottom)
);

watch(
  () => chatStore.messages.length,
  () => nextTick(scrollToBottom)
);
</script>

<style scoped>
.slide-right-enter-active {
  transition: all 250ms cubic-bezier(0, 0, 0.2, 1);
}
.slide-right-leave-active {
  transition: all 150ms cubic-bezier(0.4, 0, 1, 1);
}
.slide-right-enter-from,
.slide-right-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>
