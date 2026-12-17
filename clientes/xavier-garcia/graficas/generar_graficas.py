# Genera las 4 gráficas de las piezas explicativas de Xavier (1080x1350).
# Uso: python3 clientes/xavier-garcia/graficas/generar_graficas.py
# Solo se dibujan cifras publicadas (ver "Fuentes" en piezas-graficas-y-semana-21-dic.md).
# Lo que es conceptual lleva el sello "ESQUEMA ILUSTRATIVO" en la imagen.
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

OUT = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/inter/"
for f in ("Inter-Regular.otf", "Inter-SemiBold.otf", "Inter-Bold.otf", "Inter-ExtraBold.otf", "Inter-Black.otf"):
    if os.path.exists(FD + f):
        fm.fontManager.addfont(FD + f)
plt.rcParams["font.family"] = "Inter"

NAVY = "#0E2240"
NAVY2 = "#16325C"
BLUE = "#2F7BFF"
BLUE_L = "#8FB6FF"
YELLOW = "#F6C945"
WHITE = "#FFFFFF"
GREY = "#B9C6DA"


def lienzo():
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100)
    fig.patch.set_facecolor(NAVY)
    return fig


def cabecera(fig, titulo, subtitulo):
    lineas = titulo.count("\n") + 1
    fig.text(0.07, 0.935, titulo, color=WHITE, fontsize=50 if lineas < 3 else 46, fontweight="black", va="top", linespacing=1.05)
    fig.text(0.07, 0.775 if lineas < 3 else 0.705, subtitulo, color=YELLOW, fontsize=26, fontweight="semibold", va="top", linespacing=1.25)


def pie(fig, fuente, ilustrativo=False):
    fig.text(0.07, 0.035, fuente, color=GREY, fontsize=13.5, va="bottom", linespacing=1.35)
    fig.text(0.93, 0.965, "@javifitrainer", color=WHITE, fontsize=19, fontweight="bold", ha="right", va="bottom")
    if ilustrativo:
        fig.text(0.07, 0.965, "ESQUEMA ILUSTRATIVO · NO SON VALORES REALES", color=NAVY, fontsize=15,
                 fontweight="bold", va="bottom",
                 bbox=dict(boxstyle="round,pad=0.35", fc=YELLOW, ec="none"))


def ejes_limpios(ax):
    ax.set_facecolor(NAVY)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(colors=WHITE, length=0)


# 1 · Testosterona -----------------------------------------------------------
def testosterona():
    fig = lienzo()
    cabecera(fig, "¿Qué le quita\nmás testosterona\na un hombre?", "Caída aproximada, en %")
    ax = fig.add_axes([0.07, 0.30, 0.86, 0.37])
    ejes_limpios(ax)
    ax.barh(1, 1, height=0.5, color=BLUE)
    ax.barh(0, 10, height=0.5, color=YELLOW)
    ax.barh(0, 5, left=10, height=0.5, color=YELLOW, alpha=0.45)
    ax.text(0, 1.42, "Un año más de edad", color=WHITE, fontsize=30, fontweight="bold", va="center")
    ax.text(1.4, 1, "≈ −1 %", color=WHITE, fontsize=38, fontweight="black", va="center")
    ax.text(0, 0.42, "Una semana durmiendo 5 horas", color=WHITE, fontsize=30, fontweight="bold", va="center")
    ax.text(7.5, -0.47, "−10 a −15 %", color=YELLOW, fontsize=38, fontweight="black", va="center", ha="center")
    ax.set_xlim(0, 16)
    ax.set_ylim(-0.85, 1.75)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.text(0.07, 0.255, "La edad resta poco a poco. Dormir poco,\nla barriga y el estrés pueden restar más,\ny eso sí depende de ti.",
             color=WHITE, fontsize=23, va="top", linespacing=1.35)
    fig.text(0.07, 0.10, "Síntomas claros → analítica con tu médico.", color=YELLOW, fontsize=22, fontweight="bold")
    pie(fig, "Fuentes: estudios longitudinales de envejecimiento masculino (Harman, JCEM 2001; Feldman, JCEM 2002).\n"
             "Leproult y Van Cauter, JAMA 2011: 10 hombres jóvenes, testosterona de día. Datos de estudios distintos.")
    fig.savefig(os.path.join(OUT, "01-testosterona-edad.png"), facecolor=NAVY)
    plt.close(fig)


# 2 · Leptina ---------------------------------------------------------------
def leptina():
    fig = lienzo()
    cabecera(fig, "La dieta acaba.\nEl hambre, no.", "Leptina (la hormona que frena el hambre)\nantes y después de una dieta muy baja en calorías")
    ax = fig.add_axes([0.09, 0.27, 0.84, 0.42])
    ejes_limpios(ax)
    x = [0, 10, 62]
    y = [100, 40, 70]  # forma aproximada, solo ilustrativa
    ax.axhline(100, color=GREY, ls=(0, (6, 6)), lw=2)
    ax.text(62, 104, "nivel de partida", color=GREY, fontsize=19, ha="right", va="bottom")
    ax.plot(x, y, color=BLUE, lw=7, solid_capstyle="round", zorder=2)
    ax.scatter(x, y, s=420, color=YELLOW, zorder=3, edgecolor=NAVY, linewidth=4)
    ax.annotate("Semana 10\n−13,5 kg de media\nLa leptina se hunde", xy=(10, 40), xytext=(15, 12),
                color=WHITE, fontsize=21, fontweight="bold", va="center",
                arrowprops=dict(arrowstyle="-", color=WHITE, lw=1.5))
    ax.annotate("Un año después\nsigue por debajo\ny hay más hambre", xy=(62, 70), xytext=(61, 30),
                color=YELLOW, fontsize=21, fontweight="bold", va="center", ha="right",
                arrowprops=dict(arrowstyle="-", color=YELLOW, lw=1.5))
    ax.set_xlim(-4, 66)
    ax.set_ylim(0, 118)
    ax.set_yticks([])
    ax.set_xticks(x)
    ax.set_xticklabels(["Inicio", "Sem. 10", "Sem. 62"], fontsize=21, color=WHITE, fontweight="semibold")
    fig.text(0.07, 0.19, "No es falta de voluntad: es tu cuerpo defendiéndose.\nPor eso, mejor bajar despacio.",
             color=WHITE, fontsize=23, va="top", linespacing=1.35)
    pie(fig, "Basado en Sumithran y cols., New England Journal of Medicine, 2011 (50 personas; 10 semanas de dieta\n"
             "muy baja en calorías). La forma de la curva es aproximada: no reproduce los valores del estudio.", ilustrativo=True)
    fig.savefig(os.path.join(OUT, "02-leptina-dieta.png"), facecolor=NAVY)
    plt.close(fig)


# 3 · Cortisol --------------------------------------------------------------
def cortisol():
    import numpy as np
    fig = lienzo()
    cabecera(fig, "Sin pilas por la\nmañana, a mil\npor la noche", "Cómo se mueve el cortisol en un día")
    ax = fig.add_axes([0.09, 0.27, 0.84, 0.39])
    ejes_limpios(ax)
    h = np.linspace(7, 23, 200)
    sano = 15 + 80 * np.exp(-(h - 7.5) / 3.2)
    sano = np.where(h < 7.5, 15 + 80 * (h - 7) / 0.5, sano)
    plano = 38 + 30 * np.exp(-(h - 7.5) / 6.5)
    plano = np.where(h < 7.5, 38 + 30 * (h - 7) / 0.5, plano)
    ax.plot(h, sano, color=YELLOW, lw=7, solid_capstyle="round")
    ax.plot(h, plano, color=BLUE_L, lw=7, ls=(0, (2, 1.5)))
    ax.text(9.3, 78, "Ritmo sano:\nalto al despertar,\nbajo al acostarte", color=YELLOW, fontsize=21, fontweight="bold", va="center")
    ax.text(15.2, 62, "Estrés que no se apaga:\nla curva se aplana", color=BLUE_L, fontsize=21, fontweight="bold", va="center")
    ax.set_xlim(6.6, 23.4)
    ax.set_ylim(0, 105)
    ax.set_yticks([])
    ax.set_xticks([7, 11, 15, 19, 23])
    ax.set_xticklabels(["7:00", "11:00", "15:00", "19:00", "23:00"], fontsize=20, color=WHITE)
    fig.text(0.07, 0.19, "El cortisol no es el malo: te despierta y te activa.\nEl problema es que no baje nunca.",
             color=WHITE, fontsize=23, va="top", linespacing=1.35)
    pie(fig, "Curvas dibujadas a mano para explicar la idea. Base: el cortisol tiene un pico al despertar y baja durante el día;\n"
             "una curva diaria más plana se asocia a peor salud (Adam y cols., Psychoneuroendocrinology, 2017).", ilustrativo=True)
    fig.savefig(os.path.join(OUT, "03-cortisol-cansancio.png"), facecolor=NAVY)
    plt.close(fig)


# 4 · Insulina y carbohidratos ---------------------------------------------
def insulina():
    fig = lienzo()
    cabecera(fig, "Quitar los hidratos\nno es obligatorio", "Kilos perdidos de media en 12 meses\n609 adultos, dos dietas \"sanas\"")
    ax = fig.add_axes([0.09, 0.33, 0.84, 0.34])
    ejes_limpios(ax)
    xs = [0, 1]
    vals = [5.3, 6.0]
    ax.bar(xs, vals, width=0.58, color=[BLUE, YELLOW])
    for x, v in zip(xs, vals):
        ax.text(x, v + 0.25, f"{v:.1f} kg".replace(".", ","), color=WHITE, fontsize=44, fontweight="black", ha="center")
    ax.set_xticks(xs)
    ax.set_xticklabels(["Baja en grasa", "Baja en hidratos"], fontsize=25, color=WHITE, fontweight="bold")
    ax.tick_params(axis="x", pad=14)
    ax.set_yticks([])
    ax.set_ylim(0, 7.6)
    ax.set_xlim(-0.55, 1.55)
    fig.text(0.07, 0.25, "Diferencia: 0,7 kg, no significativa.\nLa insulina de cada uno no predijo\ncuál de las dos le iba mejor.",
             color=WHITE, fontsize=23, va="top", linespacing=1.35)
    fig.text(0.07, 0.10, "La mejor dieta es la que puedes mantener.", color=YELLOW, fontsize=23, fontweight="bold")
    pie(fig, "Fuente: Gardner y cols., JAMA, 2018 (estudio DIETFITS). Ambos grupos comieron comida poco procesada\n"
             "y con verdura; ninguno contaba calorías de forma estricta.")
    fig.savefig(os.path.join(OUT, "04-insulina-hidratos.png"), facecolor=NAVY)
    plt.close(fig)


if __name__ == "__main__":
    testosterona()
    leptina()
    cortisol()
    insulina()
    print("ok")
