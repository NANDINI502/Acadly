import { useEffect, RefObject } from 'react';

export const useAntiPaste = (ref: RefObject<HTMLElement>) => {
  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    const blockEvent = (e: Event) => {
      e.preventDefault();
      e.stopPropagation();
    };

    el.addEventListener('paste', blockEvent);
    el.addEventListener('copy', blockEvent);
    el.addEventListener('cut', blockEvent);
    el.addEventListener('contextmenu', blockEvent);
    el.addEventListener('drop', blockEvent);

    return () => {
      el.removeEventListener('paste', blockEvent);
      el.removeEventListener('copy', blockEvent);
      el.removeEventListener('cut', blockEvent);
      el.removeEventListener('contextmenu', blockEvent);
      el.removeEventListener('drop', blockEvent);
    };
  }, [ref]);
};
