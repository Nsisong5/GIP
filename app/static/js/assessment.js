/**
 * Syncs a range slider with a number input field.
 * @param {string} sliderId - The ID of the range slider element.
 * @param {string} inputId - The ID of the number input element.
 */
function syncInput(sliderId, inputId) {
    const slider = document.getElementById(sliderId);
    const input = document.getElementById(inputId);

    if (!slider || !input) return;

    slider.addEventListener('input', () => {
        input.value = slider.value;
    });

    input.addEventListener('input', () => {
        slider.value = input.value;
    });
}
