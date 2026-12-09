from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

# Базовые данные для материалов (для эмуляции обновления цен)
# В реальности эти цены должны браться из базы данных или парсера
MATERIALS_BASE = {
    "steel_3": 70, "steel_20": 85, "steel_45": 110, "galvanized": 95,
    "stainless_304": 320, "stainless_316": 450,
    "aluminum": 300, "aluminum_amg": 380, "copper": 850, "brass": 700, "titanium": 2500
}

# Данные сварки: расход присадки (кг на 1 мм толщины) и цена (₽/кг)
WELD_TYPES = {
    "mig": {"consumption": 0.15, "price": 400},
    "tig": {"consumption": 0.05, "price": 600},
    "mma": {"consumption": 0.25, "price": 250},
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/get_prices")
def get_prices():
    """
    Эмуляция получения актуальных цен.
    В будущем здесь можно подключить парсинг сайта металлобазы
    или запрос к коммерческому API.
    """
    updated_prices = {}
    for key, base_price in MATERIALS_BASE.items():
        # Эмуляция колебания цены: от -3% до +3%
        fluctuation = random.uniform(-0.03, 0.03)
        new_price = round(base_price * (1 + fluctuation))
        updated_prices[key] = new_price
    return jsonify(updated_prices)


@app.route("/calculate", methods=["POST"])
def calculate():
    data = request.get_json()

    try:
        # 1. Получаем данные из запроса
        material_key = data.get("material", "steel_3")
        weld_key = data.get("weldType", "mig")

        length_mm = float(data.get("length", 0))
        width_mm = float(data.get("width", 0))
        thickness_mm = float(data.get("thickness", 0))
        quantity = float(data.get("quantity", 1))

        # Проверка на отрицательные значения
        if length_mm < 0 or width_mm < 0 or thickness_mm < 0 or quantity < 0:
            return jsonify({"error": "Значения не могут быть отрицательными"}), 400

        # Защита от нулевого или пустого количества
        if quantity == 0:
            quantity = 1

        # 2. Данные материала
        # Важно: здесь мы берем цену, которую фронтенд прислал вместе с запросом (если он её обновил)
        # Если фронтенд не прислал цену, берем базовую
        density = 7850  # Плотность по умолчанию
        mat_price = MATERIALS_BASE.get(material_key, 70)

        # Если фронтенд передал актуальную цену и плотность, используем их
        if "density" in data and "price" in data:
            density = float(data["density"])
            mat_price = float(data["price"])

        # 3. Перевод мм -> м
        L = length_mm / 1000.0
        W = width_mm / 1000.0
        T = thickness_mm / 1000.0

        # 4. Вес одного листа (кг)
        volume_one = L * W * T  # м³
        weight_one = volume_one * density
        total_weight = weight_one * quantity

        # 5. Стоимость материала
        mat_cost = total_weight * mat_price

        # 6. Расход присадки
        weld = WELD_TYPES.get(weld_key)
        if not weld:
            return jsonify({"error": "Неизвестный вид сварки"}), 400

        consumption_rate = weld["consumption"]
        weld_price = weld["price"]

        # Расход присадки на один лист (в кг)
        consumables_one = thickness_mm * consumption_rate
        total_consumables = consumables_one * quantity

        # Стоимость присадки
        cons_cost = total_consumables * weld_price

        # 7. Итог
        total = mat_cost + cons_cost

        return jsonify({
            "weight": round(total_weight, 2),
            "matCost": round(mat_cost, 0),
            "consCost": round(cons_cost, 0),
            "totalCost": round(total, 0)
        })

    except (ValueError, TypeError):
        return jsonify({"error": "Некорректные данные в запросе"}), 400


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)  # Добавьте host='0.0.0.0'