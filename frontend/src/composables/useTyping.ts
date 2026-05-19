import { ref, watch } from "vue";

export function useTyping(speed: number = 30) {
  const displayedText = ref("");
  const isTyping = ref(false);
  let fullText = "";
  let index = 0;
  let timer: ReturnType<typeof setTimeout> | null = null;

  function type(text: string) {
    fullText = text;
    index = 0;
    displayedText.value = "";
    isTyping.value = true;
    tick();
  }

  function tick() {
    if (index < fullText.length) {
      displayedText.value += fullText[index];
      index++;
      timer = setTimeout(tick, speed);
    } else {
      isTyping.value = false;
    }
  }

  function skip() {
    if (timer) clearTimeout(timer);
    displayedText.value = fullText;
    isTyping.value = false;
  }

  function reset() {
    if (timer) clearTimeout(timer);
    displayedText.value = "";
    fullText = "";
    index = 0;
    isTyping.value = false;
  }

  return { displayedText, isTyping, type, skip, reset };
}
