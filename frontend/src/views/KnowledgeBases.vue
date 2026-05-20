<template>
  <div class="relative min-h-full">
    <header class="pt-12 pb-8 px-12">
      <div class="flex items-center justify-between">
        <div>
          <p class="text-overline text-text-tertiary tracking-widest mb-2">KNOWLEDGE</p>
          <h1 class="font-display text-display text-text-primary">Knowledge Bases</h1>
        </div>
        <button class="btn-gold" @click="openCreateModal">+ New Knowledge Base</button>
      </div>
    </header>

    <!-- List -->
    <section class="px-12 pb-12">
      <div v-if="kbStore.loading" class="text-center py-20">
        <p class="text-body text-text-secondary">Loading...</p>
      </div>

      <div v-else-if="kbStore.knowledgeBases.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body mb-2">No knowledge bases yet</p>
        <p class="text-text-tertiary text-caption">Create a knowledge base to enable RAG for your agents</p>
      </div>

      <div v-else class="space-y-4">
        <div
          v-for="kb in kbStore.knowledgeBases"
          :key="kb.id"
          class="bg-base-surface border-subtle rounded-card p-6 cursor-pointer transition-all duration-150 hover:bg-base-hover"
          @click="openDetail(kb)"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-3 mb-2">
                <Database :size="18" class="text-accent shrink-0" />
                <h3 class="text-body text-text-primary font-medium truncate">{{ kb.name }}</h3>
                <span class="px-2 py-0.5 rounded-sharp bg-accent/10 text-overline text-accent">{{ kb.chunk_strategy === 'sliding_window' ? 'Sliding' : 'Fixed' }}</span>
              </div>
              <p v-if="kb.description" class="text-caption text-text-secondary mb-3 line-clamp-2">{{ kb.description }}</p>
              <div class="flex items-center gap-4 text-overline text-text-tertiary">
                <span>{{ kb.document_count }} docs</span>
                <span>{{ kb.total_chunks }} chunks</span>
                <span>Top-{{ kb.retrieval_top_k }}</span>
                <span>≥{{ kb.retrieval_score_threshold }}</span>
              </div>
            </div>
            <div class="flex items-center gap-2 ml-4 shrink-0">
              <div class="w-1.5 h-1.5 rounded-full" :class="kb.is_active ? 'bg-success' : 'bg-text-tertiary'" />
              <button
                v-if="deleteConfirmId !== kb.id"
                class="p-2 text-text-tertiary hover:text-error transition-colors"
                @click.stop="deleteConfirmId = kb.id"
                title="Delete"
              >
                <Trash2 :size="16" />
              </button>
              <div v-else class="flex items-center gap-1" @click.stop>
                <button class="px-2 py-1 rounded-sharp text-overline bg-error/20 text-error border border-error/30 hover:bg-error/30 transition-colors" @click="handleDelete(kb.id)">Delete</button>
                <button class="px-2 py-1 rounded-sharp text-overline bg-base-elevated text-text-tertiary hover:text-text-secondary transition-colors" @click="deleteConfirmId = null">Cancel</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Detail Modal -->
    <Modal :show="!!detailKb" @close="detailKb = null; kbStore.documents = []">
      <div v-if="detailKb" class="p-8 max-h-[80vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-6">
          <h2 class="font-display text-h2 text-text-primary">{{ detailKb.name }}</h2>
          <button class="text-caption text-accent hover:underline" @click="showEditModal = true">Edit Config</button>
        </div>

        <!-- Config Summary -->
        <div class="grid grid-cols-2 gap-4 mb-8">
          <div class="bg-base-elevated rounded-card p-4">
            <p class="text-overline text-text-tertiary mb-1">CHUNK STRATEGY</p>
            <p class="text-caption text-text-primary">{{ detailKb.chunk_strategy === 'sliding_window' ? 'Sliding Window' : 'Fixed Size' }}</p>
          </div>
          <div class="bg-base-elevated rounded-card p-4">
            <p class="text-overline text-text-tertiary mb-1">CHUNK SIZE</p>
            <p class="text-caption text-text-primary">{{ detailKb.chunk_size }} chars</p>
          </div>
          <div class="bg-base-elevated rounded-card p-4">
            <p class="text-overline text-text-tertiary mb-1">OVERLAP</p>
            <p class="text-caption text-text-primary">{{ detailKb.chunk_overlap }} chars</p>
          </div>
          <div class="bg-base-elevated rounded-card p-4">
            <p class="text-overline text-text-tertiary mb-1">EMBEDDING MODEL</p>
            <p class="text-caption text-text-primary font-mono">{{ getEmbeddingModelName(detailKb) }}</p>
          </div>
          <div class="bg-base-elevated rounded-card p-4">
            <p class="text-overline text-text-tertiary mb-1">TOP K</p>
            <p class="text-caption text-text-primary">{{ detailKb.retrieval_top_k }}</p>
          </div>
          <div class="bg-base-elevated rounded-card p-4">
            <p class="text-overline text-text-tertiary mb-1">SCORE THRESHOLD</p>
            <p class="text-caption text-text-primary">{{ detailKb.retrieval_score_threshold }}</p>
          </div>
        </div>

        <!-- Documents -->
        <div class="mb-6">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-h3 text-text-primary">Documents</h3>
            <label class="btn-gold cursor-pointer">
              + Upload
              <input type="file" accept=".md,.pdf,.docx" class="hidden" @change="handleUpload" />
            </label>
          </div>

          <div v-if="kbStore.documents.length === 0" class="text-center py-10">
            <p class="text-text-tertiary text-caption">No documents uploaded yet</p>
          </div>

          <div v-else class="space-y-2">
            <div
              v-for="doc in kbStore.documents"
              :key="doc.id"
              class="flex items-center justify-between bg-base-elevated rounded-card px-4 py-3"
            >
              <div class="flex items-center gap-3 min-w-0 flex-1">
                <FileText :size="16" class="text-accent shrink-0" />
                <div class="min-w-0">
                  <p class="text-caption text-text-primary truncate">{{ doc.filename }}</p>
                  <div class="flex items-center gap-3 text-overline text-text-tertiary mt-0.5">
                    <span>{{ doc.file_type.toUpperCase() }}</span>
                    <span>{{ formatSize(doc.file_size) }}</span>
                    <span :class="{
                      'text-success': doc.status === 'completed',
                      'text-warning': doc.status === 'processing',
                      'text-error': doc.status === 'failed',
                      'text-text-tertiary': doc.status === 'pending',
                    }">{{ doc.status }}</span>
                    <span v-if="doc.status === 'completed'">{{ doc.chunk_count }} chunks</span>
                  </div>
                </div>
              </div>
              <button class="p-1.5 text-text-tertiary hover:text-error transition-colors shrink-0" @click="handleDeleteDoc(doc.knowledge_base_id, doc.id)">
                <X :size="14" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </Modal>

    <!-- Create Modal -->
    <Modal :show="showCreateModal" @close="showCreateModal = false">
      <div class="p-8 max-h-[80vh] overflow-y-auto">
        <h2 class="font-display text-h2 text-text-primary mb-6">New Knowledge Base</h2>
        <div class="space-y-5">
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">NAME</label>
            <input v-model="createForm.name" type="text" class="input-luxury w-full" placeholder="e.g. Product Docs" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">DESCRIPTION</label>
            <textarea v-model="createForm.description" class="input-luxury w-full min-h-[80px] resize-y" placeholder="What does this knowledge base contain?" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">EMBEDDING MODEL</label>
            <select v-model="createForm.embedding_key_id" class="input-luxury w-full">
              <option :value="undefined" disabled>Select an embedding model</option>
              <option v-for="k in apiKeyStore.embeddingKeys" :key="k.id" :value="k.id">{{ k.name }} ({{ k.model_name }})</option>
            </select>
            <p v-if="apiKeyStore.embeddingKeys.length === 0" class="text-caption text-warning mt-2">
              No embedding models configured. Please add one in Settings → 模型配置 → 向量模型.
            </p>
          </div>

          <!-- File Upload -->
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">UPLOAD DOCUMENTS (optional)</label>
            <div
              class="border-2 border-dashed border-subtle rounded-card p-6 text-center cursor-pointer transition-colors hover:border-accent/50 hover:bg-base-hover"
              @click="fileInputRef?.click()"
              @dragover.prevent="dragOver = true"
              @dragleave="dragOver = false"
              @drop.prevent="handleDrop"
              :class="{ 'border-accent/50 bg-base-hover': dragOver }"
            >
              <Upload :size="24" class="mx-auto mb-2 text-text-tertiary" />
              <p class="text-caption text-text-secondary mb-1">Drag files here or click to browse</p>
              <p class="text-overline text-text-tertiary">Supports .md, .pdf, .docx</p>
              <input ref="fileInputRef" type="file" accept=".md,.pdf,.docx" multiple class="hidden" @change="handleCreateFileSelect" />
            </div>
            <!-- Selected file list -->
            <div v-if="createFiles.length > 0" class="mt-3 space-y-2">
              <div v-for="(f, idx) in createFiles" :key="idx" class="flex items-center justify-between bg-base-elevated rounded-sharp px-3 py-2">
                <div class="flex items-center gap-2 min-w-0">
                  <FileText :size="14" class="text-accent shrink-0" />
                  <span class="text-caption text-text-primary truncate">{{ f.name }}</span>
                  <span class="text-overline text-text-tertiary shrink-0">{{ formatSize(f.size) }}</span>
                </div>
                <button class="p-1 text-text-tertiary hover:text-error transition-colors shrink-0" @click="createFiles.splice(idx, 1)">
                  <X :size="14" />
                </button>
              </div>
            </div>
          </div>

          <div class="border-t border-subtle pt-5">
            <p class="text-overline text-accent tracking-widest mb-4">CHUNK CONFIGURATION</p>
            <div class="space-y-4">
              <div>
                <label class="text-overline text-text-tertiary tracking-widest block mb-2">CHUNK STRATEGY</label>
                <div class="flex gap-2">
                  <button
                    class="px-4 py-2 rounded-sharp text-caption transition-all"
                    :class="createForm.chunk_strategy === 'fixed' ? 'bg-accent/20 text-accent border border-accent/50' : 'bg-base-elevated text-text-tertiary'"
                    @click="createForm.chunk_strategy = 'fixed'"
                  >Fixed Size</button>
                  <button
                    class="px-4 py-2 rounded-sharp text-caption transition-all"
                    :class="createForm.chunk_strategy === 'sliding_window' ? 'bg-accent/20 text-accent border border-accent/50' : 'bg-base-elevated text-text-tertiary'"
                    @click="createForm.chunk_strategy = 'sliding_window'"
                  >Sliding Window</button>
                </div>
              </div>
              <div class="grid grid-cols-2 gap-4">
                <div>
                  <label class="text-overline text-text-tertiary tracking-widest block mb-2">CHUNK SIZE</label>
                  <input v-model.number="createForm.chunk_size" type="number" class="input-luxury w-full" min="100" max="5000" />
                </div>
                <div>
                  <label class="text-overline text-text-tertiary tracking-widest block mb-2">OVERLAP SIZE</label>
                  <input v-model.number="createForm.chunk_overlap" type="number" class="input-luxury w-full" min="0" :max="createForm.chunk_size - 1" :disabled="createForm.chunk_strategy === 'fixed'" />
                </div>
              </div>
            </div>
          </div>

          <div class="border-t border-subtle pt-5">
            <p class="text-overline text-accent tracking-widest mb-4">RETRIEVAL CONFIGURATION</p>
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="text-overline text-text-tertiary tracking-widest block mb-2">TOP K</label>
                <input v-model.number="createForm.retrieval_top_k" type="number" class="input-luxury w-full" min="1" max="50" />
              </div>
              <div>
                <label class="text-overline text-text-tertiary tracking-widest block mb-2">SCORE THRESHOLD</label>
                <input v-model.number="createForm.retrieval_score_threshold" type="number" class="input-luxury w-full" min="0" max="1" step="0.05" />
              </div>
            </div>
          </div>
        </div>

        <div class="flex items-center justify-end gap-3 mt-8 pt-6 border-t border-subtle">
          <button class="text-caption text-text-secondary hover:text-text-primary transition-colors" @click="showCreateModal = false">Cancel</button>
          <button class="btn-gold" :disabled="createFormSubmitting" @click="handleCreate">
            {{ createFormSubmitting ? 'Creating...' : 'Create' }}
          </button>
        </div>
      </div>
    </Modal>

    <!-- Edit Modal -->
    <Modal :show="showEditModal" @close="showEditModal = false">
      <div v-if="detailKb" class="p-8 max-h-[80vh] overflow-y-auto">
        <h2 class="font-display text-h2 text-text-primary mb-6">Edit {{ detailKb.name }}</h2>
        <div class="space-y-5">
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">NAME</label>
            <input v-model="editForm.name" type="text" class="input-luxury w-full" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">DESCRIPTION</label>
            <textarea v-model="editForm.description" class="input-luxury w-full min-h-[80px] resize-y" />
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">EMBEDDING MODEL</label>
            <select v-model="editForm.embedding_key_id" class="input-luxury w-full">
              <option :value="undefined">Use default</option>
              <option v-for="k in apiKeyStore.embeddingKeys" :key="k.id" :value="k.id">{{ k.name }} ({{ k.model_name }})</option>
            </select>
          </div>
          <div>
            <label class="text-overline text-text-tertiary tracking-widest block mb-2">CHUNK STRATEGY</label>
            <div class="flex gap-2">
              <button
                class="px-4 py-2 rounded-sharp text-caption transition-all"
                :class="editForm.chunk_strategy === 'fixed' ? 'bg-accent/20 text-accent border border-accent/50' : 'bg-base-elevated text-text-tertiary'"
                @click="editForm.chunk_strategy = 'fixed'"
              >Fixed Size</button>
              <button
                class="px-4 py-2 rounded-sharp text-caption transition-all"
                :class="editForm.chunk_strategy === 'sliding_window' ? 'bg-accent/20 text-accent border border-accent/50' : 'bg-base-elevated text-text-tertiary'"
                @click="editForm.chunk_strategy = 'sliding_window'"
              >Sliding Window</button>
            </div>
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">CHUNK SIZE</label>
              <input v-model.number="editForm.chunk_size" type="number" class="input-luxury w-full" min="100" max="5000" />
            </div>
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">OVERLAP SIZE</label>
              <input v-model.number="editForm.chunk_overlap" type="number" class="input-luxury w-full" min="0" :disabled="editForm.chunk_strategy === 'fixed'" />
            </div>
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">TOP K</label>
              <input v-model.number="editForm.retrieval_top_k" type="number" class="input-luxury w-full" min="1" max="50" />
            </div>
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">SCORE THRESHOLD</label>
              <input v-model.number="editForm.retrieval_score_threshold" type="number" class="input-luxury w-full" min="0" max="1" step="0.05" />
            </div>
          </div>
        </div>

        <div class="flex items-center justify-end gap-3 mt-8 pt-6 border-t border-subtle">
          <button class="text-caption text-text-secondary hover:text-text-primary transition-colors" @click="showEditModal = false">Cancel</button>
          <button class="btn-gold" @click="handleEdit">Save</button>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch } from "vue";
import { Database, Trash2, FileText, X, Upload } from "lucide-vue-next";
import { useKnowledgeBasesStore } from "@/stores/knowledgeBases";
import { useApiKeysStore } from "@/stores/apiKeys";
import type { KnowledgeBase } from "@/api/knowledgeBases";
import Modal from "@/components/common/Modal.vue";

const kbStore = useKnowledgeBasesStore();
const apiKeyStore = useApiKeysStore();

const showCreateModal = ref(false);
const showEditModal = ref(false);
const detailKb = ref<KnowledgeBase | null>(null);
const createFormSubmitting = ref(false);
const deleteConfirmId = ref<number | null>(null);

// File upload refs
const fileInputRef = ref<HTMLInputElement | null>(null);
const createFiles = ref<File[]>([]);
const dragOver = ref(false);

const createForm = reactive({
  name: "",
  description: "",
  embedding_key_id: undefined as number | undefined,
  chunk_strategy: "fixed" as "fixed" | "sliding_window",
  chunk_size: 500,
  chunk_overlap: 50,
  retrieval_top_k: 5,
  retrieval_score_threshold: 0.5,
});

const editForm = reactive({
  name: "",
  description: "",
  embedding_key_id: undefined as number | undefined,
  chunk_strategy: "fixed" as "fixed" | "sliding_window",
  chunk_size: 500,
  chunk_overlap: 50,
  retrieval_top_k: 5,
  retrieval_score_threshold: 0.5,
});

onMounted(() => {
  kbStore.fetchKnowledgeBases();
  apiKeyStore.fetchKeys();
});

function openCreateModal() {
  Object.assign(createForm, {
    name: "", description: "", embedding_key_id: undefined,
    chunk_strategy: "fixed", chunk_size: 500, chunk_overlap: 50,
    retrieval_top_k: 5, retrieval_score_threshold: 0.5,
  });
  createFiles.value = [];
  showCreateModal.value = true;
}

function openDetail(kb: KnowledgeBase) {
  detailKb.value = kb;
  kbStore.fetchDocuments(kb.id);
  Object.assign(editForm, {
    name: kb.name,
    description: kb.description || "",
    embedding_key_id: kb.embedding_key_id ?? undefined,
    chunk_strategy: kb.chunk_strategy,
    chunk_size: kb.chunk_size,
    chunk_overlap: kb.chunk_overlap,
    retrieval_top_k: kb.retrieval_top_k,
    retrieval_score_threshold: kb.retrieval_score_threshold,
  });
}

function getEmbeddingModelName(kb: KnowledgeBase): string {
  if (kb.embedding_key_id) {
    const key = apiKeyStore.embeddingKeys.find((k) => k.id === kb.embedding_key_id);
    if (key) return key.model_name;
  }
  return kb.embedding_model || "default";
}

async function handleCreate() {
  if (!createForm.name) return;
  createFormSubmitting.value = true;
  try {
    const result = await kbStore.createKnowledgeBase({ ...createForm });
    if (result && createFiles.value.length > 0) {
      // Upload files after KB is created
      for (const file of createFiles.value) {
        await kbStore.uploadDocument(result.id, file);
      }
    }
    showCreateModal.value = false;
  } finally {
    createFormSubmitting.value = false;
  }
}

async function handleEdit() {
  if (!detailKb.value) return;
  await kbStore.updateKnowledgeBase(detailKb.value.id, { ...editForm });
  showEditModal.value = false;
  // Refresh detail
  await kbStore.fetchKnowledgeBase(detailKb.value.id);
  if (kbStore.currentKnowledgeBase) detailKb.value = kbStore.currentKnowledgeBase;
}

async function handleDelete(id: number) {
  await kbStore.deleteKnowledgeBase(id);
  deleteConfirmId.value = null;
  if (detailKb.value?.id === id) detailKb.value = null;
}

async function handleUpload(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file || !detailKb.value) return;
  await kbStore.uploadDocument(detailKb.value.id, file);
  input.value = "";
}

async function handleDeleteDoc(kbId: number, docId: number) {
  if (confirm("Delete this document?")) {
    await kbStore.deleteDocument(kbId, docId);
  }
}

// File selection for create modal
function handleCreateFileSelect(event: Event) {
  const input = event.target as HTMLInputElement;
  if (input.files) {
    for (const f of input.files) {
      createFiles.value.push(f);
    }
  }
  input.value = "";
}

function handleDrop(event: DragEvent) {
  dragOver.value = false;
  if (event.dataTransfer?.files) {
    for (const f of event.dataTransfer.files) {
      createFiles.value.push(f);
    }
  }
}

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
</script>
