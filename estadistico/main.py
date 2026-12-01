import pandas as pd 
import numpy as np 
import datetime
import seaborn as sns 
import matplotlib.pyplot as plt 
import matplotlib.dates as mdates
import matplotlib.ticker as mticker 
from matplotlib.lines import Line2D 
def leer_archivo(path:str)->pd.DataFrame: 
    """
        Args: 
            path: Ruta del archivo a leer 
        
        Return devuelve un dataframe  
    """
    return pd.read_csv(path) 

MESES = ["ene", "feb", "mar", "abr", "may", "jun",
            "jul", "ago", "sep", "oct", "nov", "dic"]

def fecha_es(valor, pos=None):
    fecha = mdates.num2date(valor)
    return f"{fecha.day:02d}-{MESES[fecha.month - 1]}"

def temperatura_media_mensual(estacion:pd.DataFrame, meses:list[str]):
    mensual=(estacion.groupby(estacion["fecha"].dt.month)[["temp_max_c", "temp_min_c"]]).mean().round(1)
    mensual.index=meses 
    mensual=(
        mensual.reset_index(names="meses")
        .melt(
            id_vars="meses", 
            var_name="tipo", 
            value_name="temperatura_c"

        )
    )
    mensual["tipo"]=mensual["tipo"].replace({ 
        "temp_max_c":"Temp. maxima", 
        "temp_min_c": "Temp. minima"
    })

    sns.set_theme(style="whitegrid")
    fig, ax=plt.subplots(figsize=(14,5))
    sns.barplot(mensual, x="meses", y="temperatura_c", hue="tipo", ax=ax) 

    for contenedor in ax.containers: 
        ax.bar_label(contenedor, fmt="%.1f", padding=2, fontsize=8) 

    ax.set_title("Temperatura media mensual")
    ax.set_xlabel("Meses")
    ax.set_ylabel("Temperatura media °C")
    ax.legend(title="Medicion")
    plt.tight_layout() 
    plt.show() 

def temperatura_por_estacion(estacion:pd.DataFrame): 
    orden=["Verano", "Otoño", "Invierno", "Primavera"]
    estado_falla=["falla", "mantenimiento"]
    fig, ax=plt.subplots(figsize=(12,6))
    sns.boxplot(data=estacion, x='estacion', y='temp_max_c',order=orden, ax=ax, showfliers=False)
    q1=estacion.groupby("estacion")["temp_max_c"].quantile(0.25).reindex(orden) 
    q2=estacion.groupby("estacion")["temp_max_c"].quantile(0.50).reindex(orden)
    q3=estacion.groupby("estacion")["temp_max_c"].quantile(0.75).reindex(orden) 
    iqr=q3-q1 
    limite_inferior=q1-1.5*iqr 
    limite_superior=q3+1.5*iqr 
    rango=np.random.default_rng(42)

    for i, est in enumerate(orden): 
        ax.text(i+0.42,q3[est], f"Q3: {q3[est]:.1f}", va="center", ha="left", fontsize=9), 
        ax.text(i+0.42,q2[est], f"Q2: {q2[est]:.1f}", va="center", ha="left", fontsize=9),
        ax.text(i+0.42,q1[est], f"Q1: {q1[est]:.1f}", va="center", ha="left", fontsize=9)

        df=estacion[estacion["estacion"]==est] 
        out =df[(df["temp_max_c"]<limite_inferior[est]) | (df["temp_max_c"]>limite_superior[est])]
        if out.empty: 
            continue 
        colores =np.where(out["estado_sensor"].isin(estado_falla), "red", "green")

        x = i + rango.uniform(-0.08, 0.08, size=len(out))  # evita superposición
        ax.scatter(x, out["temp_max_c"], c=colores, s=40,
                   edgecolors="black", linewidths=0.5, zorder=5)

    leyenda = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="green",
               markeredgecolor="black", markersize=8, label="Atípico - sensor OK"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="red",
               markeredgecolor="black", markersize=8, label="Atípico - sensor en falla/mantenimiento")
    ]
    ax.legend(handles=leyenda, loc="upper right", fontsize=9)

    ax.set_xlim(-0.5, len(orden)-0.1) 
             
             
    ax.set_title("Variabilidad de temperatura maxima por estación")
    ax.set_ylabel("Temperatura máxima °C")
    ax.set_xlabel("Estaciones")
    plt.tight_layout() 
    plt.show() 

def temperatura_maxima_superior35(estacion:pd.DataFrame, meses:list[str]): 
    df_estacion=estacion[estacion["temp_max_c"]>=35]
    df_dias= df_estacion.groupby(estacion["fecha"].dt.month).count() 
    index=df_dias.index.to_list() 
    mes= [meses[i-1] for i in index]
    df_dias.index=mes 
    df_dias=df_dias.reset_index(names="Meses")
    df_dias=df_dias[["Meses", "fecha"]]
    df_dias.rename(columns={ 
        "fecha": "Total"
    }, inplace=True)

    fig, ax=plt.subplots(figsize=(10,5)) 
    sns.barplot(data=df_dias, x='Meses', y='Total', ax=ax) 

    for conteinars in ax.containers: 
        ax.bar_label(conteinars, padding=2, fontsize=9)

    ax.set_title("Total de días que superaron los 35 °C")
    ax.set_xlabel("Meses")
    ax.set_ylabel("Dias")
    plt.tight_layout() 
    plt.show() 

def heladas(estacion:pd.DataFrame, meses:list[str]):
    df_estacion=estacion[estacion["temp_min_c"]<=0]
    heladas=(
        df_estacion.groupby(estacion["fecha"].dt.month).count()
    ) 
    mes=[meses[i-1] for i in heladas.index.to_list()]
    heladas.index=mes
    heladas=heladas.reset_index(names="Meses")
   
    heladas=heladas[["Meses", "temp_min_c"]]
    heladas.rename(columns={ 
        "temp_min_c": "Total"
    }, inplace=True)

    fig, ax=plt.subplots(figsize=(10,5)) 
    sns.barplot(data=heladas, x='Meses', y='Total', ax=ax) 
    
    for conteinars in ax.containers: 
        ax.bar_label(conteinars, padding=2, fontsize=9)
    
    ax.set_title("Total de días con temperatura bajo 0°C")
    ax.set_xlabel("Meses")
    ax.set_ylabel("Dias")
    plt.tight_layout() 
    plt.show()
 
def dias_con_lluvia(estacion:pd.DataFrame, meses:list[str]): 
    df_estacion=(
        estacion.groupby(estacion["fecha"].dt.month)[["precipitacion_mm"]].sum()
    )
    print(f"Datos precipitacion mm: {df_estacion}")
    mes=[meses[c-1] for c in df_estacion.index.to_list()]
    df_estacion.index=mes 
    df_estacion=df_estacion.reset_index(names="Meses")

    fig, ax=plt.subplots(figsize=(10,5)) 
    sns.barplot(data=df_estacion, x='Meses', y='precipitacion_mm', ax=ax) 
        
    for conteinars in ax.containers: 
        ax.bar_label(conteinars, padding=2, fontsize=9)
        
    ax.set_title("Precipitaciones (mm)")
    ax.set_xlabel("Meses")
    ax.set_ylabel("Precipitaciones (mm)")
    plt.tight_layout() 
    plt.show()
    

    
    


estacion=leer_archivo('estacion_meteorologica_2025_limpio.csv')
print("Información de valores nulos y tipos de datos")
print(estacion.info())

print("Visualizar un subconjunto de la muestra")
print(estacion.head(20))

##Se convierte fecha en formato datetime 
fecha=pd.to_datetime(estacion["fecha"], format="%Y-%m-%d", errors='coerce') 
estacion["fecha"]=fecha 

estacion["estacion"]=["Sin Datos" for i in range(365)]

## Estacion: Otoño
estacion["estacion"]=np.where(((estacion["fecha"]>=datetime.datetime(2025,3,21)) & (estacion["fecha"]<=datetime.datetime(2025,6,20))), "Otoño",estacion["estacion"])

## Estacion: Primavera 
estacion["estacion"]=np.where((
    (estacion["fecha"]>=datetime.datetime(2025,9,21)) & 
    (estacion["fecha"]<=datetime.datetime(2025,12,20))
),  "Primavera", estacion["estacion"]
)

## Estacion: Invierno
estacion["estacion"]=np.where((
    (estacion["fecha"]>=datetime.datetime(2025,6,21)) & 
    (estacion["fecha"]<=datetime.datetime(2025,9,20))
),  "Invierno", estacion["estacion"]
)

## Estacion Verano
estacion["estacion"]=np.where(
    estacion["estacion"]=='Sin Datos', 'Verano', estacion["estacion"]
)

df_estacion=estacion.melt(
    id_vars='fecha', 
    value_vars=['temp_max_c', 'temp_min_c'], 
    var_name='tipo', 
    value_name='Temperatura'
)

def temperatura_diaria(estacion:pd.DataFrame): 
    fig, ax=plt.subplots(figsize=(14,5))

    sns.lineplot(data=df_estacion, x='fecha', y='Temperatura', hue='tipo', ax=ax )

    # Marcas en el eje X: días 1 y 15 de cada mes
    ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 15]))
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(fecha_es))

    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    ax.set_xlim(estacion["fecha"].min(), estacion["fecha"].max())
    ax.set_title("Temperatura máxima y mínima diarias")
    ax.set_xlabel("Fecha")
    ax.set_ylabel("Temperatura (°C)")

    plt.tight_layout()
    plt.show()





temperatura_diaria(estacion=estacion)
temperatura_media_mensual(estacion=estacion, meses=MESES)

temperatura_por_estacion(estacion=estacion)
temperatura_maxima_superior35(estacion=estacion, meses=MESES)
heladas(estacion=estacion, meses=MESES)
dias_con_lluvia(estacion=estacion, meses=MESES)

