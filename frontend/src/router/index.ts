import { createRouter, createWebHistory } from "vue-router";
import type { RouteRecordRaw } from "vue-router";

const routes: RouteRecordRaw[] = [
  {
    path: "/",
    component: () => import("@/views/ImmersiveLayout.vue"),
    children: [
      {
        path: "",
        name: "Dashboard",
        component: () => import("@/views/Dashboard.vue"),
      },
      {
        path: "templates",
        name: "Templates",
        component: () => import("@/views/Templates.vue"),
      },
      {
        path: "agents",
        name: "Agents",
        component: () => import("@/views/Agents.vue"),
      },
      {
        path: "agents/create",
        name: "AgentCreate",
        component: () => import("@/views/AgentCreate.vue"),
      },
      {
        path: "agents/:id/edit",
        name: "AgentEdit",
        component: () => import("@/views/AgentCreate.vue"),
      },
      {
        path: "chat/:agentId",
        name: "Chat",
        component: () => import("@/views/Chat.vue"),
      },
      {
        path: "knowledge",
        name: "KnowledgeBases",
        component: () => import("@/views/KnowledgeBases.vue"),
      },
      {
        path: "databases",
        name: "Databases",
        component: () => import("@/views/Databases.vue"),
      },
      {
        path: "api-keys",
        name: "ApiKeys",
        component: () => import("@/views/ApiKeys.vue"),
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from) => {
  console.log(`[Router] Navigate: ${from.fullPath} -> ${to.fullPath}`);
});

router.afterEach((to) => {
  console.log(`[Router] Arrived: ${to.fullPath}`);
});

router.onError((error) => {
  console.error("[Router Error]", error);
});

export default router;
