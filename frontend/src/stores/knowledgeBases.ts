import { defineStore } from "pinia";
import { ref } from "vue";
import {
  knowledgeBaseApi,
  type KnowledgeBase,
  type KnowledgeBaseCreate,
  type Document,
} from "@/api/knowledgeBases";
import { useToast } from "@/composables/useToast";

export const useKnowledgeBasesStore = defineStore("knowledgeBases", () => {
  const { success, error } = useToast();
  const knowledgeBases = ref<KnowledgeBase[]>([]);
  const currentKnowledgeBase = ref<KnowledgeBase | null>(null);
  const documents = ref<Document[]>([]);
  const loading = ref(false);

  async function fetchKnowledgeBases() {
    loading.value = true;
    try {
      const res = await knowledgeBaseApi.list();
      knowledgeBases.value = res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to load knowledge bases");
    } finally {
      loading.value = false;
    }
  }

  async function fetchKnowledgeBase(id: number) {
    try {
      const res = await knowledgeBaseApi.get(id);
      currentKnowledgeBase.value = res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to load knowledge base");
    }
  }

  async function createKnowledgeBase(data: KnowledgeBaseCreate) {
    try {
      const res = await knowledgeBaseApi.create(data);
      knowledgeBases.value.unshift(res.data);
      success("Knowledge base created");
      return res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to create knowledge base");
      return null;
    }
  }

  async function updateKnowledgeBase(id: number, data: Partial<KnowledgeBaseCreate> & { is_active?: boolean }) {
    try {
      const res = await knowledgeBaseApi.update(id, data);
      const idx = knowledgeBases.value.findIndex((kb) => kb.id === id);
      if (idx >= 0) knowledgeBases.value[idx] = res.data;
      if (currentKnowledgeBase.value?.id === id) currentKnowledgeBase.value = res.data;
      success("Knowledge base updated");
      return res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to update knowledge base");
      return null;
    }
  }

  async function deleteKnowledgeBase(id: number) {
    try {
      await knowledgeBaseApi.delete(id);
      knowledgeBases.value = knowledgeBases.value.filter((kb) => kb.id !== id);
      if (currentKnowledgeBase.value?.id === id) currentKnowledgeBase.value = null;
      success("Knowledge base deleted");
      return true;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to delete knowledge base");
      return false;
    }
  }

  async function fetchDocuments(kbId: number) {
    try {
      const res = await knowledgeBaseApi.listDocuments(kbId);
      documents.value = res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to load documents");
    }
  }

  async function uploadDocument(kbId: number, file: File) {
    try {
      const res = await knowledgeBaseApi.uploadDocument(kbId, file);
      documents.value.unshift(res.data);
      // Refresh KB to update counts
      await fetchKnowledgeBase(kbId);
      success(`Document "${file.name}" uploaded and processed`);
      return res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to upload document");
      return null;
    }
  }

  async function deleteDocument(kbId: number, docId: number) {
    try {
      await knowledgeBaseApi.deleteDocument(kbId, docId);
      documents.value = documents.value.filter((d) => d.id !== docId);
      await fetchKnowledgeBase(kbId);
      success("Document deleted");
      return true;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to delete document");
      return false;
    }
  }

  return {
    knowledgeBases,
    currentKnowledgeBase,
    documents,
    loading,
    fetchKnowledgeBases,
    fetchKnowledgeBase,
    createKnowledgeBase,
    updateKnowledgeBase,
    deleteKnowledgeBase,
    fetchDocuments,
    uploadDocument,
    deleteDocument,
  };
});
