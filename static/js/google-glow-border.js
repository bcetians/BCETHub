(function () {
    function initGoogleGlowBorder() {
        const elements = document.querySelectorAll(
            ".google-glow-border"
        );

        let activeElement = null;

        elements.forEach(function (element) {
            if (
                element.dataset.googleGlowInitialized === "true"
            ) {
                return;
            }

            element.dataset.googleGlowInitialized = "true";

            let targetAngle = 0;
            let currentAngle = 0;

            let animationFrame = null;

            let isPointerInside = false;
            let isLocked = false;
            let ignoreNextClick = false;

            function normalizeAngle(angle) {
                angle %= 360;

                if (angle < 0) {
                    angle += 360;
                }

                return angle;
            }

            function shortestAngleDifference(from, to) {
                return ((to - from + 540) % 360) - 180;
            }

            function updateAngle(event) {
                const rect =
                    element.getBoundingClientRect();

                const x =
                    event.clientX - rect.left;

                const y =
                    event.clientY - rect.top;

                const centerX =
                    rect.width / 2;

                const centerY =
                    rect.height / 2;

                const angle =
                    Math.atan2(
                        y - centerY,
                        x - centerX
                    ) *
                    (180 / Math.PI);

                targetAngle =
                    normalizeAngle(angle + 90);
            }

            function animate() {
                const difference =
                    shortestAngleDifference(
                        currentAngle,
                        targetAngle
                    );

                currentAngle +=
                    difference * 0.14;

                element.style.setProperty(
                    "--glow-angle",
                    currentAngle + "deg"
                );

                if (
                    Math.abs(difference) > 0.05 &&
                    (isPointerInside || isLocked)
                ) {
                    animationFrame =
                        requestAnimationFrame(
                            animate
                        );
                } else {
                    currentAngle =
                        targetAngle;

                    element.style.setProperty(
                        "--glow-angle",
                        currentAngle + "deg"
                    );

                    animationFrame = null;
                }
            }

            function startAnimation() {
                if (!animationFrame) {
                    animationFrame =
                        requestAnimationFrame(
                            animate
                        );
                }
            }

            function stopAnimation() {
                if (animationFrame) {
                    cancelAnimationFrame(
                        animationFrame
                    );

                    animationFrame = null;
                }
            }

            function showGlow() {
                element.classList.add(
                    "is-glowing"
                );
            }

            function hideGlow() {
                if (!isLocked) {
                    element.classList.remove(
                        "is-glowing"
                    );
                }
            }

            function unlockElement() {
                isLocked = false;

                element.classList.remove(
                    "is-locked",
                    "is-glowing"
                );

                if (activeElement === element) {
                    activeElement = null;
                }

                if (!isPointerInside) {
                    stopAnimation();
                }
            }

            function lockElement(event) {
                if (
                    activeElement &&
                    activeElement !== element
                ) {
                    activeElement.dispatchEvent(
                        new CustomEvent(
                            "google-glow-unlock"
                        )
                    );
                }

                if (isLocked) {
                    unlockElement();
                    return;
                }

                updateAngle(event);

                isLocked = true;

                activeElement = element;

                showGlow();

                element.classList.add(
                    "is-locked"
                );

                startAnimation();
            }

            element.addEventListener(
                "google-glow-unlock",
                function () {
                    isLocked = false;

                    element.classList.remove(
                        "is-locked",
                        "is-glowing"
                    );

                    if (!isPointerInside) {
                        stopAnimation();
                    }
                }
            );

            element.addEventListener(
                "pointerenter",
                function (event) {
                    if (
                        event.pointerType === "touch"
                    ) {
                        return;
                    }

                    isPointerInside = true;

                    updateAngle(event);

                    showGlow();

                    startAnimation();
                }
            );

            element.addEventListener(
                "pointermove",
                function (event) {
                    if (
                        event.pointerType === "touch"
                    ) {
                        return;
                    }

                    isPointerInside = true;

                    updateAngle(event);

                    showGlow();

                    startAnimation();
                }
            );

            element.addEventListener(
                "pointerleave",
                function (event) {
                    if (
                        event.pointerType === "touch"
                    ) {
                        return;
                    }

                    isPointerInside = false;

                    if (!isLocked) {
                        hideGlow();
                        stopAnimation();
                    }
                }
            );

            element.addEventListener(
                "pointerdown",
                function (event) {
                    if (
                        event.pointerType !== "touch"
                    ) {
                        return;
                    }

                    updateAngle(event);

                    isPointerInside = true;

                    if (
                        activeElement &&
                        activeElement !== element
                    ) {
                        activeElement.dispatchEvent(
                            new CustomEvent(
                                "google-glow-unlock"
                            )
                        );
                    }

                    if (isLocked) {
                        unlockElement();

                        ignoreNextClick = true;

                        setTimeout(function () {
                            ignoreNextClick = false;
                        }, 500);

                        return;
                    }

                    isLocked = true;

                    activeElement = element;

                    showGlow();

                    element.classList.add(
                        "is-locked"
                    );

                    startAnimation();

                    ignoreNextClick = true;

                    setTimeout(function () {
                        ignoreNextClick = false;
                    }, 500);
                }
            );

            element.addEventListener(
                "pointercancel",
                function (event) {
                    if (
                        event.pointerType !== "touch"
                    ) {
                        return;
                    }

                    isPointerInside = false;

                    if (!isLocked) {
                        hideGlow();
                        stopAnimation();
                    }
                }
            );

            element.addEventListener(
                "click",
                function (event) {
                    if (ignoreNextClick) {
                        ignoreNextClick = false;
                        return;
                    }

                    if (
                        event.target.closest(
                            "a, button"
                        ) &&
                        !element.matches(
                            "a, button"
                        )
                    ) {
                        return;
                    }

                    lockElement(event);
                }
            );
        });

        document.addEventListener(
            "click",
            function (event) {
                if (!activeElement) {
                    return;
                }

                if (
                    !event.target.closest(
                        ".google-glow-border"
                    )
                ) {
                    activeElement.dispatchEvent(
                        new CustomEvent(
                            "google-glow-unlock"
                        )
                    );

                    activeElement = null;
                }
            },
            true
        );
    }

    if (
        document.readyState === "loading"
    ) {
        document.addEventListener(
            "DOMContentLoaded",
            initGoogleGlowBorder
        );
    } else {
        initGoogleGlowBorder();
    }
})();

// profile pop-up
(() => {
    let overlay, popupImage;
    let previousOverflow = "";

    let scale = 1;
    let posX = 0;
    let posY = 0;

    let pointers = new Map();
    let startX = 0;
    let startY = 0;
    let initialDistance = 0;
    let initialScale = 1;

    function createPopup() {
        if (overlay) return;

        overlay = document.createElement("div");
        overlay.className = "profile-pop-overlay";

        popupImage = document.createElement("img");
        popupImage.className = "profile-pop-image";
        popupImage.draggable = false;

        overlay.appendChild(popupImage);
        document.body.appendChild(overlay);

        overlay.addEventListener("click", (e) => {
            if (e.target === overlay) closePopup();
        });

        popupImage.addEventListener("pointerdown", (e) => {
            e.preventDefault();

            popupImage.setPointerCapture(e.pointerId);

            pointers.set(e.pointerId, {
                x: e.clientX,
                y: e.clientY
            });

            if (pointers.size === 1) {
                startX = e.clientX - posX;
                startY = e.clientY - posY;

                popupImage.classList.add("dragging");
            }

            if (pointers.size === 2) {
                const pts = [...pointers.values()];

                initialDistance = Math.hypot(
                    pts[0].x - pts[1].x,
                    pts[0].y - pts[1].y
                );

                initialScale = scale;
            }
        });

        popupImage.addEventListener("pointermove", (e) => {
            if (!pointers.has(e.pointerId)) return;

            pointers.set(e.pointerId, {
                x: e.clientX,
                y: e.clientY
            });

            if (pointers.size === 1) {
                posX = e.clientX - startX;
                posY = e.clientY - startY;

                updateTransform();
            }

            if (pointers.size === 2) {
                const pts = [...pointers.values()];

                const distance = Math.hypot(
                    pts[0].x - pts[1].x,
                    pts[0].y - pts[1].y
                );

                if (initialDistance > 0) {
                    scale = Math.min(
                        5,
                        Math.max(
                            1,
                            initialScale * distance / initialDistance
                        )
                    );

                    updateTransform();
                }
            }
        });

        function releasePointer(e) {
            pointers.delete(e.pointerId);

            if (pointers.size === 1) {
                const point = [...pointers.values()][0];

                startX = point.x - posX;
                startY = point.y - posY;
            }

            if (pointers.size === 0) {
                popupImage.classList.remove("dragging");
                popupImage.classList.add("returning");

                posX = 0;
                posY = 0;
                scale = 1;

                updateTransform();

                setTimeout(() => {
                    popupImage.classList.remove("returning");
                }, 350);
            }
        }

        popupImage.addEventListener("pointerup", () => {
            popupImage.classList.add("returning");

            setTimeout(() => {
                popupImage.classList.remove("returning");
            }, 350);
        });
        popupImage.addEventListener("pointercancel", releasePointer);
        popupImage.addEventListener("lostpointercapture", releasePointer);

        // Mouse wheel zoom
        overlay.addEventListener("wheel", (e) => {
            if (!overlay.classList.contains("active")) return;

            e.preventDefault();

            scale = Math.min(
                5,
                Math.max(1, scale * (e.deltaY < 0 ? 1.15 : 0.87))
            );

            updateTransform();
        }, { passive: false });

        // Double click zoom
        popupImage.addEventListener("dblclick", () => {
            scale = scale > 1 ? 1 : 2.5;

            if (scale === 1) {
                posX = 0;
                posY = 0;
            }

            updateTransform();
        });
    }

    function updateTransform() {
        popupImage.style.transform =
            `translate3d(${posX}px, ${posY}px, 0) scale(${scale})`;
    }

    function resetTransform() {
        scale = 1;
        posX = 0;
        posY = 0;
        pointers.clear();

        if (popupImage) {
            popupImage.classList.remove("dragging");
            updateTransform();
        }
    }

    function openPopup(img) {
        createPopup();
        resetTransform();

        popupImage.src = img.currentSrc || img.src;
        popupImage.alt = img.alt || "";

        previousOverflow = document.body.style.overflow;
        document.body.style.overflow = "hidden";

        overlay.classList.add("active");
    }

    function closePopup() {
        if (!overlay) return;

        overlay.classList.remove("active");
        document.body.style.overflow = previousOverflow;

        resetTransform();
    }

    document.addEventListener("click", (e) => {
        if (!(e.target instanceof Element)) return;

        const img = e.target.closest('img[id="profile-pop"]');

        if (img) openPopup(img);
    });

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") closePopup();
    });
})();


// Blue Tick User & Club

document.addEventListener('DOMContentLoaded', () => {

    // User Blue Tick
    document.querySelectorAll('.blue-tick-user i').forEach(icon => {
        icon.setAttribute('data-lucide', 'badge-check');
    });

    // Club Blue Tick
    document.querySelectorAll('.blue-tick-club i').forEach(icon => {
        // icon.setAttribute('data-lucide', 'shield-check');
        icon.setAttribute('data-lucide', 'badge-check');
    });

    // Render Icons
    lucide.createIcons();

});