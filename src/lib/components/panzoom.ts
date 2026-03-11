export function panzoom(node: HTMLElement, apiObj: Record<string, () => void>) {
  let scale = 1, x = 0, y = 0;
  let dragging = false, pinching = false;
  let lastX = 0, lastY = 0, pinchDist = 0;
  const MIN = 0.5, MAX = 10, STEP = 0.25;

  const update = () => {
    node.style.transform = `translate(${x}px, ${y}px) scale(${scale})`;
  };

  // Expose methods back to the component for the buttons
  apiObj.zoomIn = () => { scale = Math.min(MAX, scale + STEP); update(); };
  apiObj.zoomOut = () => { scale = Math.max(MIN, scale - STEP); update(); };
  apiObj.reset = () => { scale = 1; x = 0; y = 0; update(); };

  const onWheel = (e: WheelEvent) => {
    e.preventDefault();
    const delta = -e.deltaY * 0.001;
    scale = Math.min(MAX, Math.max(MIN, scale * (1 + delta * 3)));
    update();
  };

  const onMouseDown = (e: MouseEvent) => {
    dragging = true; lastX = e.clientX; lastY = e.clientY;
    node.style.cursor = 'grabbing';
  };

  // Attach move/up to window so dragging doesn't break if mouse leaves the image
  const onMouseMove = (e: MouseEvent) => {
    if (!dragging) return;
    x += e.clientX - lastX; y += e.clientY - lastY;
    lastX = e.clientX; lastY = e.clientY;
    update();
  };
  const onMouseUp = () => { dragging = false; node.style.cursor = 'grab'; };

  const getPinchDist = (touches: TouchList) => Math.hypot(touches[0].clientX - touches[1].clientX, touches[0].clientY - touches[1].clientY);

  const onTouchStart = (e: TouchEvent) => {
    if (e.touches.length === 2) { pinching = true; pinchDist = getPinchDist(e.touches); }
    else if (e.touches.length === 1) { dragging = true; lastX = e.touches[0].clientX; lastY = e.touches[0].clientY; }
  };

  const onTouchMove = (e: TouchEvent) => {
    e.preventDefault();
    if (pinching && e.touches.length === 2) {
      const d = getPinchDist(e.touches);
      scale = Math.min(MAX, Math.max(MIN, scale * (d / pinchDist)));
      pinchDist = d; update();
    } else if (dragging && e.touches.length === 1) {
      x += e.touches[0].clientX - lastX; y += e.touches[0].clientY - lastY;
      lastX = e.touches[0].clientX; lastY = e.touches[0].clientY; update();
    }
  };

  const onTouchEnd = () => { dragging = false; pinching = false; };

  node.style.cursor = 'grab';
  node.style.willChange = 'transform';
  node.addEventListener('wheel', onWheel, { passive: false });
  node.addEventListener('mousedown', onMouseDown);
  window.addEventListener('mousemove', onMouseMove);
  window.addEventListener('mouseup', onMouseUp);
  node.addEventListener('touchstart', onTouchStart, { passive: false });
  node.addEventListener('touchmove', onTouchMove, { passive: false });
  node.addEventListener('touchend', onTouchEnd);

  return {
    destroy() {
      node.removeEventListener('wheel', onWheel);
      node.removeEventListener('mousedown', onMouseDown);
      window.removeEventListener('mousemove', onMouseMove);
      window.removeEventListener('mouseup', onMouseUp);
      node.removeEventListener('touchstart', onTouchStart);
      node.removeEventListener('touchmove', onTouchMove);
      node.removeEventListener('touchend', onTouchEnd);
    }
  }
}