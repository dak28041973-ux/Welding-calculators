document.addEventListener("DOMContentLoaded", function() {
    // Получаем все элементы
    const material = document.getElementById('material');
    const length = document.getElementById('length');
    const width = document.getElementById('width');
    const thickness = document.getElementById('thickness');
    const quantity = document.getElementById('quantity');
    const weldType = document.getElementById('weldType');

    const weightEl = document.getElementById('weight');
    const matCostEl = document.getElementById('matCost');
    const consCostEl = document.getElementById('consCost');
    const totalEl = document.getElementById('totalCost');

    function calculate() {
        // 1. Материал
        const matOption = material.options[material.selectedIndex];
        const density = parseFloat(matOption.dataset.density) || 0;
        const matPrice = parseFloat(matOption.dataset.price) || 0;

        // 2. Размеры и количество (защита от пустых полей через || 0)
        const L = (parseFloat(length.value) || 0) / 1000;
        const W = (parseFloat(width.value) || 0) / 1000;
        const T = (parseFloat(thickness.value) || 0) / 1000;
        const qty = parseFloat(quantity.value) || 1;

        // 3. Вес одного листа и общий вес
        const volume = L * W * T;
        const weightOne = volume * density;
        const totalWeight = weightOne * qty;

        // 4. Стоимость материала
        const matCost = totalWeight * matPrice;

        // 5. Расход присадки (считаем от толщины в мм)
        const weldOption = weldType.options[weldType.selectedIndex];
        const consumptionRate = parseFloat(weldOption.dataset.consumption) || 0;
        const weldPrice = parseFloat(weldOption.dataset.price) || 0;

        const consumablesOne = (T * 1000) * consumptionRate;
        const totalConsumables = consumablesOne * qty;
        const consCost = totalConsumables * weldPrice;

        // 6. Итоговая сумма
        const total = matCost + consCost;

        // Вывод на экран
        weightEl.textContent = totalWeight.toFixed(2);
        matCostEl.textContent = matCost.toFixed(0);
        consCostEl.textContent = consCost.toFixed(0);
        totalEl.textContent = total.toFixed(0);
    }

    // Слушатели событий
    material.addEventListener('change', calculate);
    length.addEventListener('input', calculate);
    width.addEventListener('input', calculate);
    thickness.addEventListener('input', calculate);
    quantity.addEventListener('input', calculate);
    weldType.addEventListener('change', calculate);

    // Первый запуск при загрузке страницы
    calculate();
});