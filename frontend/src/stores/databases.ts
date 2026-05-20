import { defineStore } from "pinia";
import { ref } from "vue";
import { databaseApi, type DatabaseConfig, type DatabaseConfigCreate } from "@/api/databases";
import { useToast } from "@/composables/useToast";

export const useDatabasesStore = defineStore("databases", () => {
  const { success, error } = useToast();
  const databases = ref<DatabaseConfig[]>([]);
  const loading = ref(false);

  async function fetchDatabases() {
    loading.value = true;
    try {
      const res = await databaseApi.list();
      databases.value = res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to load databases");
    } finally {
      loading.value = false;
    }
  }

  async function createDatabase(data: DatabaseConfigCreate) {
    try {
      const res = await databaseApi.create(data);
      databases.value.unshift(res.data);
      success("Database connection created");
      return res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to create database connection");
      return null;
    }
  }

  async function updateDatabase(id: number, data: Partial<DatabaseConfigCreate> & { is_active?: boolean }) {
    try {
      const res = await databaseApi.update(id, data);
      const idx = databases.value.findIndex((d) => d.id === id);
      if (idx >= 0) databases.value[idx] = res.data;
      success("Database connection updated");
      return res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to update database connection");
      return null;
    }
  }

  async function deleteDatabase(id: number) {
    try {
      await databaseApi.delete(id);
      databases.value = databases.value.filter((d) => d.id !== id);
      success("Database connection deleted");
      return true;
    } catch (e: any) {
      error(e.response?.data?.detail || "Failed to delete database connection");
      return false;
    }
  }

  async function testConnection(id: number) {
    try {
      const res = await databaseApi.testConnection(id);
      if (res.data.success) {
        success(res.data.message);
      } else {
        error(res.data.message);
      }
      return res.data;
    } catch (e: any) {
      error(e.response?.data?.detail || "Connection test failed");
      return null;
    }
  }

  return {
    databases,
    loading,
    fetchDatabases,
    createDatabase,
    updateDatabase,
    deleteDatabase,
    testConnection,
  };
});
