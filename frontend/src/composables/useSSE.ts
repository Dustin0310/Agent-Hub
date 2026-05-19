import { ref } from "vue";

export function useSSE() {
  const isStreaming = ref(false);
  const error = ref<string | null>(null);

  function startSSE(
    url: string,
    body: Record<string, unknown>,
    onChunk: (text: string) => void,
    onDone?: () => void
  ) {
    isStreaming.value = true;
    error.value = null;

    const controller = new AbortController();

    fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const reader = response.body?.getReader();
        if (!reader) throw new Error("No reader");

        const decoder = new TextDecoder();
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          const text = decoder.decode(value, { stream: true });
          const lines = text.split("\n");
          for (const line of lines) {
            if (line.startsWith("data: ")) {
              const data = line.slice(6);
              if (data === "[DONE]") {
                isStreaming.value = false;
                onDone?.();
                return;
              }
              try {
                const parsed = JSON.parse(data);
                if (parsed.content) onChunk(parsed.content);
              } catch {
                onChunk(data);
              }
            }
          }
        }
        isStreaming.value = false;
        onDone?.();
      })
      .catch((err) => {
        if (err.name !== "AbortError") {
          error.value = err.message;
        }
        isStreaming.value = false;
      });

    return controller;
  }

  return { isStreaming, error, startSSE };
}
