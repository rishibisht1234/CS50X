function syncCategoryOptions() {
    const typeSelect = document.querySelector("#transaction-type");
    const categorySelect = document.querySelector("#category-select");
    if (!typeSelect || !categorySelect) {
        return;
    }

    const selectedType = typeSelect.value;
    let firstVisible = null;

    for (const option of categorySelect.options) {
        const matches = option.dataset.type === selectedType;
        option.hidden = !matches;
        option.disabled = !matches;
        if (matches && firstVisible === null) {
            firstVisible = option;
        }
    }

    if (categorySelect.selectedOptions[0]?.disabled && firstVisible) {
        firstVisible.selected = true;
    }
}

document.addEventListener("DOMContentLoaded", () => {
    syncCategoryOptions();

    const typeSelect = document.querySelector("#transaction-type");
    if (typeSelect) {
        typeSelect.addEventListener("change", syncCategoryOptions);
    }

    for (const form of document.querySelectorAll("form[data-confirm]")) {
        form.addEventListener("submit", (event) => {
            if (!confirm(form.dataset.confirm)) {
                event.preventDefault();
            }
        });
    }
});
