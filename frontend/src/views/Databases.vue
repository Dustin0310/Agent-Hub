<template>
  <div class="relative min-h-full">
    <header class="pt-12 pb-8 px-12">
      <div class="flex items-center justify-between">
        <div>
          <p class="text-overline text-text-tertiary tracking-widest mb-2">DATABASES</p>
          <h1 class="font-display text-display text-text-primary">Database Connections</h1>
        </div>
        <button class="btn-gold" @click="openCreateModal">+ New Connection</button>
      </div>
    </header>

    <!-- List -->
    <section class="px-12 pb-12">
      <div v-if="dbStore.loading" class="text-center py-20">
        <p class="text-body text-text-secondary">Loading...</p>
      </div>

      <div v-else-if="dbStore.databases.length === 0" class="text-center py-20">
        <p class="text-text-secondary text-body mb-2">No database connections yet</p>
        <p class="text-text-tertiary text-caption">Add a database connection so agents can query real data</p>
      </div>

      <div v-else class="space-y-4">
        <div
          v-for="db in dbStore.databases"
          :key="db.id"
          class="bg-base-surface border-subtle rounded-card p-6 transition-all duration-150 hover:bg-base-hover"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-3 mb-2">
                <Server :size="18" class="text-accent shrink-0" />
                <h3 class="text-body text-text-primary font-medium truncate">{{ db.name }}</h3>
                <span class="px-2 py-0.5 rounded-sharp bg-accent/10 text-overline text-accent uppercase">{{ db.db_type }}</span>
              </div>
              <p v-if="db.description" class="text-caption text-text-secondary mb-3 line-clamp-2">{{ db.description }}</p>
              <div class="flex items-center gap-4 text-overline text-text-tertiary">
                <span>{{ db.host || 'local' }}:{{ db.port || (db.db_type === 'mysql' ? 3306 : db.db_type === 'postgresql' ? 5432 : '-') }}</span>
                <span>{{ db.database_name }}</span>
                <span v-if="db.username">{{ db.username }}</span>
              </div>
            </div>
            <div class="flex items-center gap-2 ml-4 shrink-0">
              <div class="w-1.5 h-1.5 rounded-full" :class="db.is_active ? 'bg-success' : 'bg-text-tertiary'" />
              <button
                class="px-3 py-1.5 rounded-sharp text-overline border border-subtle hover:border-accent/50 hover:text-accent transition-all"
                :disabled="testingId === db.id"
                @click.stop="testDb(db.id)"
              >
                {{ testingId === db.id ? 'Testing...' : 'Test' }}
              </button>
              <button
                class="p-2 text-text-tertiary hover:text-accent transition-colors"
                @click.stop="openEditModal(db)"
              >
                <Pencil :size="14" />
              </button>
              <button
                v-if="deleteConfirmId !== db.id"
                class="p-2 text-text-tertiary hover:text-error transition-colors"
                @click.stop="deleteConfirmId = db.id"
              >
                <Trash2 :size="14" />
              </button>
              <div v-else class="flex items-center gap-2">
                <button class="text-overline text-error hover:underline" @click.stop="confirmDelete(db.id)">Delete</button>
                <button class="text-overline text-text-tertiary hover:underline" @click.stop="deleteConfirmId = null">Cancel</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Create / Edit Modal -->
    <Teleport to="body">
      <div v-if="showModal" class="fixed inset-0 z-50 flex items-center justify-center">
        <div class="absolute inset-0 bg-black/60 backdrop-blur-sm" @click="closeModal" />
        <div class="relative bg-base-surface border border-subtle rounded-card p-8 w-full max-w-lg max-h-[90vh] overflow-y-auto">
          <h2 class="text-h2 text-text-primary mb-6">{{ isEdit ? 'Edit Connection' : 'New Connection' }}</h2>

          <div class="space-y-5">
            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">NAME</label>
              <input v-model="form.name" type="text" class="input-luxury w-full" placeholder="e.g. Production MySQL" />
            </div>

            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">DESCRIPTION</label>
              <textarea v-model="form.description" class="input-luxury w-full min-h-[60px] resize-y" placeholder="Optional description..." />
            </div>

            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">DATABASE TYPE</label>
              <select v-model="form.db_type" class="input-luxury w-full">
                <option value="mysql">MySQL</option>
                <option value="postgresql">PostgreSQL</option>
                <option value="sqlite">SQLite</option>
              </select>
            </div>

            <template v-if="form.db_type !== 'sqlite'">
              <div class="grid grid-cols-3 gap-4">
                <div class="col-span-2">
                  <label class="text-overline text-text-tertiary tracking-widest block mb-2">HOST</label>
                  <input v-model="form.host" type="text" class="input-luxury w-full" placeholder="localhost" />
                </div>
                <div>
                  <label class="text-overline text-text-tertiary tracking-widest block mb-2">PORT</label>
                  <input v-model.number="form.port" type="number" class="input-luxury w-full" :placeholder="form.db_type === 'postgresql' ? '5432' : '3306'" />
                </div>
              </div>

              <div>
                <label class="text-overline text-text-tertiary tracking-widest block mb-2">USERNAME</label>
                <input v-model="form.username" type="text" class="input-luxury w-full" placeholder="root" />
              </div>

              <div>
                <label class="text-overline text-text-tertiary tracking-widest block mb-2">PASSWORD</label>
                <input v-model="form.password" type="password" class="input-luxury w-full" :placeholder="isEdit ? 'Leave empty to keep current' : 'Enter password'" />
              </div>
            </template>

            <div>
              <label class="text-overline text-text-tertiary tracking-widest block mb-2">DATABASE NAME{{ form.db_type === 'sqlite' ? ' (FILE PATH)' : '' }}</label>
              <input v-model="form.database_name" type="text" class="input-luxury w-full" :placeholder="form.db_type === 'sqlite' ? './data/mydb.sqlite3' : 'my_database'" />
            </div>
          </div>

          <div class="flex items-center justify-end gap-3 mt-8 pt-6 border-t border-subtle">
            <button class="text-caption text-text-secondary hover:text-text-primary transition-colors" @click="closeModal">Cancel</button>
            <button class="btn-gold" @click="handleSubmit">
              {{ isEdit ? 'Update' : 'Create' }}
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { Server, Pencil, Trash2 } from "lucide-vue-next";
import { useDatabasesStore } from "@/stores/databases";
import type { DatabaseConfig } from "@/api/databases";

const dbStore = useDatabasesStore();

const showModal = ref(false);
const isEdit = ref(false);
const editingId = ref<number | null>(null);
const deleteConfirmId = ref<number | null>(null);
const testingId = ref<number | null>(null);

const defaultForm = {
  name: "",
  description: "",
  db_type: "mysql" as "mysql" | "postgresql" | "sqlite",
  host: "localhost",
  port: 3306 as number | null,
  database_name: "",
  username: "",
  password: "",
};

const form = ref({ ...defaultForm });

onMounted(() => {
  dbStore.fetchDatabases();
});

function openCreateModal() {
  isEdit.value = false;
  editingId.value = null;
  form.value = { ...defaultForm };
  showModal.value = true;
}

function openEditModal(db: DatabaseConfig) {
  isEdit.value = true;
  editingId.value = db.id;
  form.value = {
    name: db.name,
    description: db.description || "",
    db_type: db.db_type,
    host: db.host || "localhost",
    port: db.port,
    database_name: db.database_name,
    username: db.username || "",
    password: "",
  };
  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
}

async function handleSubmit() {
  if (!form.value.name || !form.value.database_name) return;

  const payload: any = {
    name: form.value.name,
    description: form.value.description || undefined,
    db_type: form.value.db_type,
    database_name: form.value.database_name,
  };

  if (form.value.db_type !== "sqlite") {
    payload.host = form.value.host || undefined;
    payload.port = form.value.port || undefined;
    payload.username = form.value.username || undefined;
    if (form.value.password) {
      payload.password = form.value.password;
    }
  }

  if (isEdit.value && editingId.value) {
    await dbStore.updateDatabase(editingId.value, payload);
  } else {
    await dbStore.createDatabase(payload);
  }
  closeModal();
}

async function testDb(id: number) {
  testingId.value = id;
  await dbStore.testConnection(id);
  testingId.value = null;
}

async function confirmDelete(id: number) {
  await dbStore.deleteDatabase(id);
  deleteConfirmId.value = null;
}
</script>
