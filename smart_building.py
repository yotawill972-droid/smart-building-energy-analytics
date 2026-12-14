# Smart Energy Analytics for a Passive House
# Student: Linson Princewill YOTA KUETE

# ----- 1. Imports -----
import numpy as np
import matplotlib.pyplot as plt

# ----- 2. Dataset loading -----
FILENAME = "energydata_complete.csv"

def load_dataset(filename):
    with open(filename, "r") as file:
        lines = file.readlines()
    print("Total lines:", len(lines))
    print("Observations:", len(lines) - 1)
    print(repr(lines[0]))
    # --- A2 : noms des colonnes ---
    raw_names = lines[0].strip().split(",")
    header = []
    for name in raw_names:
        clean_name = name.replace('"', '')
        header.append(clean_name)
    print("Number of columns:", len(header))
    for i, col_name in enumerate(header):
        print(i, col_name)
    print("Position de Appliances:", header.index("Appliances"))
    print("Position de T_out:", header.index("T_out"))
    print("Position de RH_5:", header.index("RH_5"))
    # --- A3 : convertir et stocker en tuples ---
    data = []
    empty_count = 0
    for line in lines[1:]:
        parts = line.strip().split(",")
        values = [parts[0].replace('"', '')]
        for text in parts[1:]:
            clean = text.replace('"', '').strip()
            if clean == "":
                empty_count += 1
                values.append(None)
            else:
                values.append(float(clean))
        data.append(tuple(values))
    print("Nombre d'observations:", len(data))
    print("le nombre de valeurs dans une observation :", len(data[0]))
    print("nombre de valeurs manquante:", empty_count)
    print("4 premières valeurs:", data[0][:4])
    print(type(data[0]), type(data[0][0]), type(data[0][1]))
    return header, data

# ----- 3. Data processing -----
def split_date(date_text):
    date_part, time_part = date_text.split(" ")
    year, month, day = date_part.split("-")
    hour, minute, second = time_part.split(":")
    return (int(year), int(month), int(day), int(hour))

def classify_column(name):
    if name == "date":
        return "time"
    elif name == "Appliances" or name == "lights":
        return "energy"
    elif name.startswith("rv"):
        return "test"
    elif name.endswith("_out") or name in ("Press_mm_hg", "Windspeed", "Visibility", "Tdewpoint"):
        return "weather"
    elif name == "T6" or name == "RH_6":
        return "outdoor_sensor"
    elif name.startswith("RH_"):
        return "indoor_humidity"
    elif name.startswith("T"):
        return "indoor_temperature"
    else:
        return "unknown"

def search_sensors(keyword, header):
    found = []
    for name in header:
        if keyword.lower() in name.lower():
            found.append(name)
    return found

def get_column(data, header, col_name):
    position = header.index(col_name)
    values = []
    for row in data:
        values.append(row[position])
    return values

# ----- 4. Building information -----
room_numbers = (1, 2, 3, 4, 5, 7, 8, 9)

room_names = ("Kitchen", "Living room", "Laundry room", "Office", "Bathroom",
              "Ironing room", "Teenager room 2", "Parents' room")

def build_building(weather_variables):
    rooms = {}
    for i in range(len(room_names)):
        number = room_numbers[i]
        rooms[room_names[i]] = {"temperature_sensor": "T" + str(number),
                                "humidity_sensor": "RH_" + str(number)}
    building = {
        "name": "Passive House",
        "location": "Stambruges, Belgium",
        "data_file": FILENAME,
        "interval_minutes": 10,
        "rooms": rooms,
        "outdoor": {"north_side": {"temperature_sensor": "T6", "humidity_sensor": "RH_6"},
                    "weather_station": weather_variables},
        "energy": {"Appliances": "Wh per 10 minutes", "lights": "Wh per 10 minutes"},
    }
    return building

# ----- 5. Sensor management -----
energy_sensors = ("Appliances", "lights")

# ----- 6. Monitoring functions -----
ALERT_THRESHOLD = 300.0   # seuil illustratif, pas une norme officielle

def calculate_mean(values):
    if len(values) == 0:
        return None
    total = 0
    for value in values:
        total += value
    return total / len(values)

def calculate_max(values):
    largest = values[0]
    for value in values:
        if value > largest:
            largest = value
    return largest

def calculate_min(values):
    smallest = values[0]
    for value in values:
        if value < smallest:
            smallest = value
    return smallest

wh_to_kwh = lambda wh: wh / 1000

def check_temperature(value, low=18.0, high=25.0):
    if value < low:
        return "LOW"
    elif value > high:
        return "HIGH"
    else:
        return "NORMAL"

def average_humidity(data, header, sensor):
    values = get_column(data, header, sensor)
    return calculate_mean(values)

def check_humidity(value, low=30.0, high=60.0):
    if value < low:
        return "DRY"
    elif value > high:
        return "HUMID"
    else:
        return "NORMAL"

def energy_alerts(data, header, threshold=None):
    if threshold is None:
        threshold = ALERT_THRESHOLD
    position = header.index("Appliances")
    alerts = []
    for row in data:
        if row[position] > threshold:
            alerts.append((row[0], row[position]))
    return alerts

def consumption_level(value):
    if value <= 100:
        return "normal"
    elif value <= 300:
        return "elevated"
    else:
        return "high"

def calculate_median(values):
    if len(values) == 0:
        return None
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]
    else:
        return (ordered[middle - 1] + ordered[middle]) / 2

def calculate_std(values):
    if len(values) == 0:
        return None
    mean = calculate_mean(values)
    total = 0
    for value in values:
        total += (value - mean) ** 2
    return (total / len(values)) ** 0.5

def energy_statistics(data, header, col_name="Appliances", start_hour=None, end_hour=None):
    position = header.index(col_name)
    if start_hour is not None and end_hour is None:
        end_hour = start_hour
    values = []
    for row in data:
        hour = split_date(row[0])[3]
        if start_hour is None or start_hour <= hour <= end_hour:
            values.append(row[position])
    if len(values) == 0:
        return None
    return {"count": len(values), "mean": calculate_mean(values),
            "median": calculate_median(values), "std": calculate_std(values)}

def round_stats(result):
    if result is None:
        return None
    rounded = {}
    for key, value in result.items():
        rounded[key] = round(value, 2)
    return rounded

# ----- 7. NumPy calculations -----
def strength_label(r):
    if abs(r) < 0.3:
        return "weak"
    elif abs(r) <= 0.7:
        return "moderate"
    else:
        return "strong"

def print_correlation(appliances, name, values):
    r = np.corrcoef(appliances, values)[0, 1]
    print(f"Appliances vs {name}: r = {r:.3f} ({strength_label(r)})")
    return r

# ----- 8. Visualizations -----
def plot_hourly_profile(hourly_mean, hourly_lights):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(range(24), hourly_mean, color="tab:blue", marker="o", label="Appliances")
    ax.plot(range(24), hourly_lights, color="tab:orange", marker="s", label="Lights")
    ax.set_title("Average energy use by hour")
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Wh per 10 minutes")
    ax.set_xticks(range(0, 24, 2))
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig("figures/fig1_hourly_profile.png", dpi=150)

def plot_core_figure(appliances, hourly_mean, t_out, peak_hour):
    # --- G2a : histogramme ---

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    mean_value = np.mean(appliances)
    axes[0].hist(appliances, bins=20, color="steelblue", edgecolor="white")
    axes[0].axvline(mean_value, color="red", linestyle="--", label=f"Mean = {mean_value:.1f} Wh")
    axes[0].set_title("Distribution of appliance energy")
    axes[0].set_xlabel("Wh per 10 minutes")
    axes[0].set_ylabel("Number of observations")
    axes[0].legend()

    # --- G2b : diagramme en barres ---
    bar_colors = []
    for h in range(24):
        if h == peak_hour:
            bar_colors.append("darkorange")
        else:
            bar_colors.append("seagreen")
    axes[1].bar(range(24), hourly_mean, color=bar_colors)
    axes[1].set_title("Average appliance energy by hour")
    axes[1].set_xlabel("Hour of day")
    axes[1].set_ylabel("Wh per 10 minutes")
    axes[1].set_xticks(range(0, 24, 3))
    axes[1].grid(True, axis="y")

    # --- G2c : nuage de points et régression ---
    axes[2].scatter(t_out, appliances, s=3, alpha=0.2, color="grey")
    slope, intercept = np.polyfit(t_out, appliances, 1)
    print(f"Regression line: Appliances = {slope:.2f} * T_out + {intercept:.2f}")
    x_line = np.linspace(t_out.min(), t_out.max(), 100)
    y_line = slope * x_line + intercept
    axes[2].plot(x_line, y_line, color="red", label=f"y = {slope:.2f}x + {intercept:.2f}")
    axes[2].set_title("Appliances vs outdoor temperature")
    axes[2].set_xlabel("Outdoor temperature (°C)")
    axes[2].set_ylabel("Wh per 10 minutes")
    axes[2].legend()
    fig.tight_layout()
    fig.savefig("figures/fig2_core_analysis.png", dpi=150)

def plot_correlation_heatmap(corr_matrix, corr_names):
    fig, ax = plt.subplots(figsize=(8, 7))
    image = ax.imshow(corr_matrix, cmap="coolwarm", vmin=-1, vmax=1)
    fig.colorbar(image, ax=ax, label="Correlation coefficient r")
    ax.set_xticks(range(9))
    ax.set_xticklabels(corr_names, rotation=45, ha="right")
    ax.set_yticks(range(9))
    ax.set_yticklabels(corr_names)
    for i in range(len(corr_names)):
        for j in range(len(corr_names)):
            ax.text(j, i, f"{corr_matrix[i, j]:.2f}", ha="center", va="center",
                    fontsize=8)
    ax.set_title("Correlation matrix")
    fig.tight_layout()
    fig.savefig("figures/fig3_correlation_heatmap.png", dpi=150)

# ----- Séance 4 : questions conceptuelles -----
# 1. La figure est l'image entière ; un axes est un graphique à l'intérieur.
# 2. On obtient une figure et un tableau de 3 axes ; le deuxième graphique se dessine
#   avec axes[1].
# 3. Sans unité, le lecteur ne sait pas ce que représentent les nombres.
# 4. Un histogramme montre la répartition, dont les nombreuses faibles valeurs et la
#   longue traîne.
# 5. La pente (1.91) est la variation en Wh par 10 minutes pour 1 C de plus dehors ;
#   l'ordonnée à l'origine (83.53) est la valeur de la droite à 0 C.
# 6. Fixer -1 à 1 fait que chaque couleur correspond toujours à la même valeur de r.
# 7. Les sections rendent le code lisible et main() lance tout depuis un seul point.

# ----- 9. Main program -----
# Partie la plus difficile à déplacer : les variables partagées entre les séances, désormais dans main().
def main():
    header, data = load_dataset(FILENAME)
    empty_count = 0
    for row in data:
        empty_count += row.count(None)

    # ===== SESSION 1: Python Fundamentals and Building Data Management =====
    # --- A4 : 5 premiers et 5 derniers ---
    i_appliances = header.index("Appliances")
    i_lights = header.index("lights")
    i_t1 = header.index("T1")
    i_t_out = header.index("T_out")
    print("--- 5 premiers enregistrements ---")
    for row in data[:5]:
        print(f"{row[0]} | Appliances: {row[i_appliances]:6.1f} Wh | lights: {row[i_lights]:4.1f} Wh"
              f" | T1: {row[i_t1]:5.2f} C | T_out: {row[i_t_out]:5.2f} C")
    print("--- 5 derniers ---")
    for row in data[-5:]:
        print(f"{row[0]} | Appliances: {row[i_appliances]:6.1f} Wh | lights: {row[i_lights]:4.1f} Wh"
              f" | T1: {row[i_t1]:5.2f} C | T_out: {row[i_t_out]:5.2f} C")
    print("première observation:", split_date(data[0][0]))
    print("dernière observation:", split_date(data[-1][0]))
    print("test observation:", split_date("2016-03-15 08:40:00"))
    # --- A6 : qualité des données ---
    print("Empty values:", empty_count)
    bad_humidity = 0
    for name in header:
        if name.startswith("RH"):
            position = header.index(name)
            for row in data:
                if row[position] < 0 or row[position] > 100:
                    bad_humidity += 1
    i_rh6 = header.index("RH_6")
    count_low = 0
    count_one = 0
    first_date = None
    last_date = None
    for row in data:
        if row[i_rh6] < 5:
            count_low += 1
        if row[i_rh6] == 1.0:
            count_one += 1
            if first_date is None:
                first_date = row[0]
            last_date = row[0]
    print("Humidity values outside 0-100 %:", bad_humidity)
    print("RH_6 values below 5 %:", count_low)
    print("RH_6 values equal to 1.0 %:", count_one)
    print("First date with RH_6 = 1.0:", first_date)
    print("Last date with RH_6 = 1.0:", last_date)
    for name in ["T1", "T6", "T_out", "Tdewpoint", "RH_5", "rv2", "lights", "date"]:
        print(name, classify_column(name))
    # --- B2 : listes de capteurs ---
    temperature_sensors = []
    humidity_sensors = []
    weather_variables = []
    category_counts = {}
    for name in header:
        category = classify_column(name)
        if category == "indoor_temperature":
            temperature_sensors.append(name)
        elif category == "indoor_humidity":
            humidity_sensors.append(name)
        elif category == "weather":
            weather_variables.append(name)
        if category in category_counts:
            category_counts[category] += 1
        else:
            category_counts[category] = 1
    print("Temperature sensors:", temperature_sensors)
    print("Humidity sensors:", humidity_sensors)
    print("Weather variables:", weather_variables)
    print(category_counts)
    print("Total:", sum(category_counts.values()))
    for keyword in ["RH", "out", "point", "kitchen", "T"]:
        result = search_sensors(keyword, header)
        print(keyword, "->", result, len(result))
    # --- C1 : listes ---
    print("First:", temperature_sensors[0], "Last:", temperature_sensors[-1], "Third:", temperature_sensors[2])
    print("First three:", temperature_sensors[:3])
    print("Last three:", temperature_sensors[-3:])
    print("Every second:", temperature_sensors[::2])
    all_room_sensors = temperature_sensors + humidity_sensors
    print("All room sensors:", len(all_room_sensors))
    print("T6" in temperature_sensors, "T5" in temperature_sensors, "RH_9" not in humidity_sensors)
    check_list = temperature_sensors.copy()
    check_list.append("T6")
    print("After append:", check_list)
    check_list.insert(0, "T_out")
    print("After insert:", check_list)
    check_list.remove("T_out")
    print("After remove:", check_list)
    last = check_list.pop()
    print("pop() returned:", last)
    print("After pop:", check_list)
    del check_list[0]
    print("After del:", check_list)
    print("Original list length:", len(temperature_sensors))
    print(len(room_numbers), len(room_names))
    kitchen_sensor = ("T1", "Kitchen", "°C")
    code, room, unit = kitchen_sensor
    print(code, room, unit)
    energy_positions = (header.index("Appliances"), header.index("lights"))
    print(energy_positions)
    # data[0][1] = 0
    # TypeError: 'tuple' object does not support item assignment
    # energy_sensors.append("heating")
    # AttributeError: 'tuple' object has no attribute 'append'
    # --- C3 : ensembles ---
    print("Columns:", len(header), "unique names:", len(set(header)))
    temperature_rooms = set()
    for name in temperature_sensors:
        temperature_rooms.add(name[1:])
    humidity_rooms = set()
    for name in humidity_sensors:
        humidity_rooms.add(name[3:])
    print("Rooms with both sensors:", sorted(temperature_rooms & humidity_rooms))
    all_numbers = set()
    for number in range(1, 10):
        all_numbers.add(str(number))
    print("Missing room number:", all_numbers - temperature_rooms)
    rh_set = set(search_sensors("RH", header))
    out_set = set(search_sensors("out", header))
    print("Intersection:", rh_set & out_set)
    print("Union:", rh_set | out_set, len(rh_set | out_set))
    months = set()
    days = set()
    dates = []
    for row in data:
        year, month, day, hour = split_date(row[0])
        months.add((year, month))
        days.add((year, month, day))
        dates.append(row[0])
    print("Months:", sorted(months))
    print("Number of days:", len(days))
    print("Dates:", len(dates), "unique dates:", len(set(dates)))
    maintenance_log = ["T1", "RH_5", "T3", "RH_5", "T9", "T1", "RH_6"]
    seen = set()
    duplicates = set()
    for name in maintenance_log:
        if name in seen:
            duplicates.add(name)
        else:
            seen.add(name)
    print("Duplicates in log:", sorted(duplicates))
    lights_values = set()
    for row in data:
        lights_values.add(row[i_lights])
    print("Different lights values:", sorted(lights_values))
    # --- D1 : dictionnaire imbriqué ---
    building = build_building(weather_variables)
    print(building["rooms"]["Kitchen"]["temperature_sensor"])
    print(building["rooms"]["Bathroom"]["humidity_sensor"])
    print(building["outdoor"]["weather_station"][0])
    print("Number of rooms:", len(building["rooms"]))
    building["outdoor"]["north_side"]["status"] = "RH_6 suspicious, not used"
    # building["rooms"]["Garage"]   -> KeyError: 'Garage'
    print("Garage ->", building["rooms"].get("Garage"))
    for room_name, sensors in building["rooms"].items():
        print(f"{room_name:16} {sensors['temperature_sensor']:4} {sensors['humidity_sensor']}")
    # --- D2 : catégories ---
    sensor_categories = {}
    for name in header:
        category = classify_column(name)
        if category not in sensor_categories:
            sensor_categories[category] = []
        sensor_categories[category].append(name)
    for category, names in sensor_categories.items():
        print(category, len(names), names)
    # --- D3 : résumé ---
    sensor_summary = {}
    for room_name, sensors in building["rooms"].items():
        code = sensors["temperature_sensor"]
        position = header.index(code)
        sensor_summary[code] = {"room": room_name, "column_index": position,
                                "first_value": data[0][position], "last_value": data[-1][position]}
    for code, info in sensor_summary.items():
        print(f"{code:4}{info['room']:16} col {info['column_index']:2} "
              f"first {info['first_value']:.2f} last {info['last_value']:.2f}")
    # ----- Séance 1 : questions d'interprétation -----
    # A1 Le dernier caractère de lines[0] est le retour à la ligne \n. Il y a une
    #   observation de moins que de lignes car la première ligne est l'en-tête.
    # A2 T6/RH_6 (capteur extérieur, pas une pièce), Tdewpoint, rv1 et rv2 sont les noms les
    #   moins attendus.
    # A3 Un tuple n'est pas modifiable : une mesure ne peut pas être changée par erreur.
    # A4 De janvier à mai, T_out passe de 6.60 C à 22.20 C et la cuisine (T1) de 19.89 C à
    #   25.50 C.
    # A5 Des nombres peuvent être comparés et calculés, par exemple pour choisir les heures
    #   17 à 20.
    # A6 Les valeurs suspectes de RH_6 apparaissent d'avril à mai 2016. On ne supprime
    #   aucune ligne : on exclut RH_6 et on utilise RH_out.
    # B1 Tdewpoint commence par T : si le test startswith("T") passait en premier, il serait
    #   classé comme température intérieure.
    # B2 Un capteur T10 irait automatiquement dans temperature_sensors.
    # B3 Aucun nom de colonne ne contient le mot kitchen. "T" renvoie aussi date et lights
    #   car ils contiennent la lettre t.
    # C1 "T6" n'est pas dans temperature_sensors car il est dehors et la liste ne contient
    #   que les capteurs intérieurs.
    # C2 Avantage : les observations sont protégées. Inconvénient : on ne peut pas corriger
    #   une valeur sur place.
    # C3 Il n'y a pas de pièce numéro 6 : le capteur 6 est installé dehors, côté nord.
    # D1 Python lit building["rooms"], puis ["Kitchen"], puis ["temperature_sensor"], ce qui
    #   donne "T1".
    # D2 sensor_categories est plus riche : il contient les noms des capteurs, pas seulement
    #   leur nombre.
    # D3 La salle de repassage a le plus changé (17.20 à 24.50 C). Une première et une
    #   dernière valeur ne suffisent pas à décrire une pièce.
    # ----- Séance 1 : questions conceptuelles -----
    # 1. Une liste est modifiable, un tuple non. check_list est une liste car on la modifie
    #   ; chaque observation est un tuple car elle doit rester intacte.
    # 2. Un ensemble ne garde que des valeurs uniques. Il a facilité la recherche de la
    #   pièce manquante et des doublons du journal.
    # 3. Un dictionnaire imbriqué contient des dictionnaires comme valeurs. Python lit
    #   building["rooms"], puis ["Bathroom"], puis ["humidity_sensor"], et obtient "RH_5".
    # 4. Le fichier donne du texte. float() est nécessaire pour additionner, comparer et
    #   faire des moyennes.
    # 5. T_out et Tdewpoint commencent aussi par T, donc le test météo doit passer avant.
    # 6. new_list = old_list donne un second nom à la même liste ; .copy() crée une liste
    #   indépendante.
    # 7. remove() supprime par valeur, pop() supprime et renvoie un élément (le dernier par
    #   défaut), del supprime par position.
    # 8. Des entiers permettent de comparer et de regrouper les observations par heure ou
    #   par mois.
    # 9. Une valeur manquante est vide (aucune ici). Une valeur suspecte existe mais est peu
    #   probable, comme RH_6 = 1.0 %.
    # 10. Les noms des pièces viennent de la documentation du jeu de données. Le rapport
    #   doit le dire car le CSV ne les contient pas.

    # ===== SESSION 2: Python Functions and Building Monitoring =====
    appliances = get_column(data, header, "Appliances")
    lights = get_column(data, header, "lights")
    t_out = get_column(data, header, "T_out")
    rh_bathroom = get_column(data, header, "RH_5")
    print("Appliances:", len(appliances), "values, first three:", appliances[:3])
    all_agree = True
    for name, values, unit in [("Appliances", appliances, "Wh"), ("T_out", t_out, "C"),
                               ("RH_5", rh_bathroom, "%")]:
        mean = calculate_mean(values)
        largest = calculate_max(values)
        smallest = calculate_min(values)
        print(f"{name:11} mean {mean:.2f} {unit} | max {largest:.2f} {unit} | min {smallest:.2f} {unit}")
        if (round(mean, 2) != round(sum(values) / len(values), 2)
                or largest != max(values) or smallest != min(values)):
            all_agree = False
    print("All own functions agree with the built-in functions:", all_agree)
    print("wh_to_kwh(430) =", wh_to_kwh(430))
    total_appliances_kwh = 0
    for value in appliances:
        total_appliances_kwh += wh_to_kwh(value)
    total_lights_kwh = 0
    for value in lights:
        total_lights_kwh += wh_to_kwh(value)
    share = total_lights_kwh / (total_appliances_kwh + total_lights_kwh) * 100
    print(f"Total appliance energy: {total_appliances_kwh:.2f} kWh")
    print(f"Total lighting energy: {total_lights_kwh:.2f} kWh")
    print(f"Lighting share of the total: {share:.2f} %")
    print("First three values in kWh:", list(map(wh_to_kwh, appliances))[:3])
    # --- E4 ---
    room_means = {}
    for room_name, sensors in building["rooms"].items():
        values = get_column(data, header, sensors["temperature_sensor"])
        room_means[room_name] = calculate_mean(values)
    print("Room ranking by mean temperature")
    ranking = sorted(room_means.items(), key=lambda item: item[1], reverse=True)
    for rank, (room_name, mean) in enumerate(ranking, start=1):
        print(f"{rank}. {room_name} {mean:.2f} C")
    print("Five highest appliance values")
    for row in sorted(data, key=lambda row: row[i_appliances], reverse=True)[:5]:
        print(row[0], row[i_appliances], "Wh")
    print(sorted(room_means))
    print(check_temperature(17.5), check_temperature(21.0), check_temperature(26.2),
          check_temperature(21.0, high=20.0))
    for room_name, sensors in building["rooms"].items():
        counts = {"LOW": 0, "NORMAL": 0, "HIGH": 0}
        for value in get_column(data, header, sensors["temperature_sensor"]):
            label = check_temperature(value)
            counts[label] += 1
        low_percent = counts["LOW"] / len(data) * 100
        print(f"{room_name:16} LOW: {counts['LOW']} NORMAL: {counts['NORMAL']} "
              f"HIGH: {counts['HIGH']} (LOW: {low_percent:.1f} %)")
    print(check_humidity(25), check_humidity(45), check_humidity(75))
    for sensor in humidity_sensors:
        print(f"{sensor} average: {average_humidity(data, header, sensor):.2f} %")
    for sensor in ["RH_5", "RH_1"]:
        counts = {"DRY": 0, "NORMAL": 0, "HUMID": 0}
        for value in get_column(data, header, sensor):
            counts[check_humidity(value)] += 1
        print(sensor, "DRY:", counts["DRY"], "NORMAL:", counts["NORMAL"], "HUMID:", counts["HUMID"])
    humid_dates = []
    i_rh5 = header.index("RH_5")
    for row in data:
        if check_humidity(row[i_rh5]) == "HUMID":
            humid_dates.append(row[0])
    print("First HUMID readings in the bathroom:", humid_dates[:3])
    alert_list = energy_alerts(data, header)
    print("Alerts above", ALERT_THRESHOLD, "Wh:", len(alert_list))
    print("First three alerts:", alert_list[:3])
    print("Alerts above 500 Wh:", len(energy_alerts(data, header, threshold=500)))
    levels = {"normal": 0, "elevated": 0, "high": 0}
    for value in appliances:
        levels[consumption_level(value)] += 1
    print("Levels:", levels)
    print("Whole dataset:", round_stats(energy_statistics(data, header)))
    print("Hour 18:", round_stats(energy_statistics(data, header, start_hour=18)))
    print("Hours 0-5:", round_stats(energy_statistics(data, header, start_hour=0, end_hour=5)))
    print("Hours 17-20:", round_stats(energy_statistics(data, header, start_hour=17, end_hour=20)))
    print("Lights, all:", round_stats(energy_statistics(data, header, col_name="lights")))
    print("Hours 10-8:", round_stats(energy_statistics(data, header, start_hour=10, end_hour=8)))
    # ----- Séance 2 : questions d'interprétation -----
    # E1 Passer data et header en paramètres rend la fonction réutilisable et testable avec
    #   tout jeu de données de même structure.
    # E2 La moyenne est de 97.69 Wh et le maximum de 1080 Wh : la consommation est surtout
    #   modérée, avec de courts pics importants.
    # E3 1928.01 kWh d'électroménager en environ 4,5 mois. La comparaison avec un autre
    #   foyer reste grossière : taille, occupants, saison et chauffage diffèrent.
    # E4 Les cinq plus fortes valeurs sont entre 15h40 et 19h00. La cuisine ou des machines
    #   pourraient les expliquer (hypothèse).
    # E5 Sous 18 C le plus souvent : chambre des parents (23.0 %) et salle de bain (18.6 %),
    #   peut-être moins chauffées ou moins occupées. La plage 18-25 C est illustrative, ce
    #   n'est pas une norme.
    # E6 Les douches peuvent expliquer l'humidité de la salle de bain. Un pic court compte
    #   moins qu'une longue période ; il faudrait la durée, la ventilation et l'usage de la
    #   pièce.
    # E7 1131 alertes, soit 5.7 % des observations. 300 Wh vaut environ trois fois la
    #   moyenne (97.69 Wh) et reste loin du maximum : un niveau illustratif raisonnable.
    # E8 La moyenne (97.69 Wh) dépasse la médiane (60 Wh) à cause de quelques fortes
    #   valeurs. Le soir (155.46 Wh) consomme environ 3 fois plus que la nuit (50.59 Wh) et
    #   varie davantage (écart-type 131.69 contre 18.89).
    # ----- Séance 2 : questions conceptuelles -----
    # 1. Le paramètre est le nom dans la définition (col_name) ; l'argument est la valeur
    #   donnée à l'appel ("Appliances").
    # 2. print() affiche seulement ; return renvoie une valeur que l'on peut stocker et
    #   réutiliser, ce qu'exigent les tâches suivantes.
    # 3. Une variable locale disparaît à la fin de la fonction, comme alerts dans
    #   energy_alerts().
    # 4. ALERT_THRESHOLD est partagée par tout le programme. Si une fonction la modifiait,
    #   d'autres résultats changeraient sans prévenir.
    # 5. Une lambda est une fonction d'une ligne, comme wh_to_kwh. On utilise def quand il y
    #   a plusieurs instructions.
    # 6. items() donne des paires (pièce, moyenne), key=lambda item: item[1] trie sur la
    #   moyenne, reverse=True met la plus grande en premier.
    # 7. Un argument optionnel a une valeur par défaut. energy_statistics() peut prendre
    #   toutes les données, une heure, un intervalle, ou un intervalle invalide qui renvoie
    #   None.
    # 8. L'heure 0 est valide mais vaut False, donc "if not start_hour" sélectionnerait tout
    #   par erreur.
    # 9. La médiane (60 Wh) n'est pas tirée vers le haut par les rares valeurs très élevées,
    #   contrairement à la moyenne (97.69 Wh).
    # 10. Un grand écart-type signifie que la consommation change beaucoup pendant la
    #   période choisie.
    # 11. Les plages sont choisies pour l'enseignement. Un vrai bâtiment exige la norme
    #   officielle de son pays, de son usage et de la saison.

    # ===== SESSION 3: NumPy and Building Energy Analysis =====
    # --- F1a ---
    appliances = np.array(get_column(data, header, "Appliances"))
    lights = np.array(get_column(data, header, "lights"))
    t_out = np.array(get_column(data, header, "T_out"))
    print("shape:", appliances.shape, "size:", appliances.size,
          "ndim:", appliances.ndim, "dtype:", appliances.dtype)
    print("First five:", appliances[:5])
    appliances_kwh = appliances / 1000
    print(f"Total appliance energy: {np.sum(appliances_kwh):.2f} kWh")
    print("Same as Session 2:", round(float(np.sum(appliances_kwh)), 6) == round(total_appliances_kwh, 6))
    # --- F1b ---
    temperature_arrays = []
    for sensor in temperature_sensors:
        temperature_arrays.append(np.array(get_column(data, header, sensor)))
    indoor_temperature = np.column_stack(temperature_arrays)
    humidity_arrays = []
    for sensor in humidity_sensors:
        humidity_arrays.append(np.array(get_column(data, header, sensor)))
    indoor_humidity = np.column_stack(humidity_arrays)
    energy = np.column_stack((appliances, lights))
    total_energy = appliances + lights
    print("indoor_temperature: shape", indoor_temperature.shape, "size", indoor_temperature.size,
          "ndim", indoor_temperature.ndim, "dtype", indoor_temperature.dtype)
    print("indoor_humidity: shape", indoor_humidity.shape)
    print("energy: shape", energy.shape)
    print("total_energy first three:", total_energy[:3])
    # --- F1c ---
    print("First:", appliances[0], "Last:", appliances[-1], "Last three:", appliances[-3:])
    print("First row:", indoor_temperature[0])
    print("First kitchen temperature:", indoor_temperature[0, 0])
    bathroom = temperature_sensors.index("T5")
    print("First three bathroom temperatures:", indoor_temperature[:3, bathroom])
    position = np.argmax(appliances)
    print("Highest consumption on:", data[position][0])
    print("Values above 300 Wh:", appliances[appliances > 300].size)
    print("Same as Session 2 alert count:", appliances[appliances > 300].size == len(alert_list))
    # --- F2a ---
    print(f"{'Statistic':10} {'Appliances':>16} {'lights':>16}")
    for label, function, unit in [("Mean", np.mean, "Wh"), ("Median", np.median, "Wh"),
                                  ("Variance", np.var, "Wh^2"), ("Std", np.std, "Wh"),
                                  ("Maximum", np.max, "Wh"), ("Minimum", np.min, "Wh")]:
        print(f"{label:10} {function(appliances):11.2f} {unit:4} {function(lights):11.2f} {unit:4}")
    values = get_column(data, header, "Appliances")
    agree = (round(np.mean(appliances), 6) == round(calculate_mean(values), 6)
             and round(np.median(appliances), 6) == round(calculate_median(values), 6)
             and round(np.std(appliances), 6) == round(calculate_std(values), 6))
    print("NumPy agrees with my Session 2 functions:", agree)
    # --- F2b ---
    print(f"T_out: mean {np.mean(t_out):.2f} C, median {np.median(t_out):.2f}, "
          f"variance {np.var(t_out):.2f}, std {np.std(t_out):.2f}, "
          f"max {np.max(t_out):.2f}, min {np.min(t_out):.2f}")
    room_mean_values = np.mean(indoor_temperature, axis=0)
    room_min_values = np.min(indoor_temperature, axis=0)
    room_max_values = np.max(indoor_temperature, axis=0)
    room_std_values = np.std(indoor_temperature, axis=0)
    for i in range(len(room_names)):
        print(f"{room_names[i]:16} mean {room_mean_values[i]:6.2f} min {room_min_values[i]:6.2f} "
              f"max {room_max_values[i]:6.2f} std {room_std_values[i]:5.2f}")
    print(f"Overall indoor mean: {np.mean(indoor_temperature):.2f} C")
    indoor_mean = np.mean(indoor_temperature, axis=1)
    print("indoor_mean shape:", indoor_mean.shape)
    # --- F3 ---
    hour_list = []
    for row in data:
        hour_list.append(split_date(row[0])[3])
    hours = np.array(hour_list)
    print("hours: shape", hours.shape, "dtype", hours.dtype)
    counts = np.bincount(hours, minlength=24)
    print(counts)
    print("Observations per hour sum to:", counts.sum())
    sums = np.bincount(hours, weights=appliances, minlength=24)
    hourly_mean = sums / counts
    print("Hour Count Mean (Wh)")
    for h in range(24):
        print(f"{h:4} {counts[h]:5} {hourly_mean[h]:9.2f}")
    peak_hour = int(np.argmax(hourly_mean))
    low_hour = int(np.argmin(hourly_mean))
    print(f"Highest mean consumption: hour {peak_hour} ({hourly_mean[peak_hour]:.2f} Wh)")
    print(f"Lowest mean consumption: hour {low_hour} ({hourly_mean[low_hour]:.2f} Wh)")
    check_mask = appliances[hours == peak_hour].mean()
    check_session2 = energy_statistics(data, header, start_hour=peak_hour)["mean"]
    print(f"Check with mask: {check_mask:.2f} Check with Session 2: {check_session2:.2f}")
    hourly_lights = np.bincount(hours, weights=lights, minlength=24) / counts
    print("Highest mean lighting: hour", np.argmax(hourly_lights))
    print("Lowest mean lighting: hour", np.argmin(hourly_lights))
    sensor_r = {}
    print_correlation(appliances, "T_out", t_out)
    print_correlation(appliances, "mean indoor temp", indoor_mean)
    for i in range(len(temperature_sensors)):
        name = temperature_sensors[i]
        sensor_r[name] = print_correlation(appliances, name, indoor_temperature[:, i])
    print_correlation(appliances, "mean indoor RH", np.mean(indoor_humidity, axis=1))
    for i in range(len(humidity_sensors)):
        name = humidity_sensors[i]
        sensor_r[name] = print_correlation(appliances, name, indoor_humidity[:, i])
    print_correlation(appliances, "lights", lights)
    print_correlation(appliances, "rv1 (control)", np.array(get_column(data, header, "rv1")))
    ordered_sensors = sorted(sensor_r.items(), key=lambda item: item[1])
    print("Strongest positive indoor sensor:", ordered_sensors[-1][0])
    print("Most negative indoor sensor:", ordered_sensors[0][0])
    # --- F4b ---
    corr_names = ["Appliances", "lights", "T1", "T2", "T3", "RH_1", "RH_2", "RH_3", "T_out"]
    corr_arrays = []
    for name in corr_names:
        corr_arrays.append(np.array(get_column(data, header, name)))
    corr_matrix = np.corrcoef(corr_arrays)
    print("Matrix shape:", corr_matrix.shape)
    print("Diagonal:", np.diag(corr_matrix))
    print("Symmetric:", round(corr_matrix[2, 3], 10) == round(corr_matrix[3, 2], 10))
    print(" " * 11, end="")
    for name in corr_names:
        print(f"{name:>11}", end="")
    print()
    for i in range(len(corr_names)):
        print(f"{corr_names[i]:11}", end="")
        for j in range(len(corr_names)):
            print(f"{corr_matrix[i, j]:11.2f}", end="")
        print()
    pairs = []
    for i in range(len(corr_names)):
        for j in range(i + 1, len(corr_names)):
            pairs.append((corr_names[i], corr_names[j], float(corr_matrix[i, j])))
    print("Number of pairs:", len(pairs))
    print("Strongest positive pairs:", sorted(pairs, key=lambda pair: pair[2], reverse=True)[:3])
    print("Most negative pairs:", sorted(pairs, key=lambda pair: pair[2])[:3])
    # ----- Séance 3 : questions d'interprétation -----
    # F1a On ne peut pas diviser une liste par un nombre ; un tableau applique l'opération à
    #   chaque élément.
    # F1b Une ligne représente les 8 pièces à un instant ; une colonne représente une pièce
    #   sur toute la période.
    # F1c Le masque booléen est plus court ; la boucle montre chaque étape plus clairement.
    # F2a Les lumières ont une médiane de 0 Wh et une moyenne de 3.80 Wh : elles sont
    #   éteintes plus de la moitié du temps. L'écart-type des appareils (102.52) dépasse la
    #   moyenne (97.69) : usage très irrégulier.
    # F2b Moyenne intérieure 20.82 C contre 7.41 C dehors, soit environ 13.4 C de plus. Le
    #   salon varie le plus (écart-type 2.19), peut-être à cause de l'occupation ou du
    #   soleil. Les moyennes concordent avec le classement de la séance 2.
    # F3 La consommation est minimale la nuit (3 h, 48.24 Wh), monte le matin et culmine à
    #   18 h (190.36 Wh). Les lumières culminent à 20 h, peut-être à cause de l'obscurité et
    #   des habitudes du soir (hypothèse).
    # F4a r = 0.099 avec T_out : faible, mais plus grand en valeur absolue que le témoin rv1
    #   (-0.011). Le profil horaire marqué suggère que l'heure explique mieux la
    #   consommation.
    # ----- Séance 3 : interprétation de la tâche F4b -----
    # 1. Paires les plus fortes : T1-T3 (0.89), RH_1-RH_3 (0.84), T1-T2 (0.84). Les pièces
    #   d'une même maison partagent chauffage, air et météo.
    # 2. Il n'y a aucune corrélation négative forte : la plus négative est T2-RH_2 (-0.17),
    #   qui est faible.
    # 3. Appliances est faiblement corrélée avec les huit autres variables ; la plus forte
    #   est lights (0.20).
    # 4. T1 et T_out (0.68) peuvent toutes deux dépendre de la saison : cela ne prouve pas
    #   que l'une cause l'autre.
    # ----- Séance 3 : questions conceptuelles -----
    # 1. Un tableau NumPy contient des valeurs d'un seul type et calcule sur toutes à la
    #   fois ; une liste ne le fait pas directement.
    # 2. indoor_temperature a la forme (19735, 8), la taille 157880, ndim 2 et le dtype
    #   float64.
    # 3. axis=0 donne un résultat par colonne (8 pièces) ; axis=1 donne un résultat par
    #   ligne (19735 instants).
    # 4. L'écart-type mesure la dispersion : 102.52 Wh pour les appareils contre 7.94 Wh
    #   pour les lumières.
    # 5. La variance est la moyenne des écarts au carré (Wh^2) ; sa racine carrée revient en
    #   Wh.
    # 6. Chaque valeur est ajoutée dans la case de son heure, ce qui donne 24 sommes.
    # 7. r mesure à quel point deux grandeurs varient ensemble en ligne droite : +1 même
    #   sens, -1 sens opposés, 0 aucun lien linéaire.
    # 8. corr(x, y) est égal à corr(y, x), et chaque variable est parfaitement corrélée avec
    #   elle-même.
    # 9. Un troisième facteur peut agir sur les deux variables, par exemple la saison pour
    #   T1 et T_out.
    # 10. rv1 est aléatoire : son r (-0.011) montre à quoi ressemble une absence de lien.

    # ===== SESSION 4: Matplotlib Visualization =====
    plot_hourly_profile(hourly_mean, hourly_lights)
    plot_core_figure(appliances, hourly_mean, t_out, peak_hour)
    plot_correlation_heatmap(corr_matrix, corr_names)
    plt.show()
    # ----- Séance 4 : questions d'interprétation -----
    # G1 Les appareils culminent à 18 h et les lumières à 20 h. La courbe des lumières est
    #   petite par rapport à celle des appareils.
    # G2a La plupart des observations sont vers les faibles valeurs. La distribution est
    #   asymétrique : quelques fortes valeurs placent la moyenne (97.7 Wh) au-delà de la
    #   plus haute barre.
    # G2b La consommation est forte en fin d'après-midi et le soir, faible la nuit.
    # G2c La droite monte un peu (1.91 Wh par C), mais la tendance est faible face à la
    #   dispersion des points, en accord avec r = 0.099.
    # G3 Le bloc rouge le plus foncé hors diagonale est celui des températures T1-T3. La
    #   ligne Appliances est pâle en comparaison.


main()
