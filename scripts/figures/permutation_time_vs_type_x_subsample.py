from utils import *
from plotnine import *
import pandas as pd
from statistics import stdev

exps = [100, 1000, 10000, 20000, 50000, 100000]
types = ["ecoli", "senterica", "humangut"]
value_name = "3_time_permutation(s)"

ddf = {"exps": [], "types": [], value_name: [] }

relative_stdevs = []
for exp in exps:
    for type in types:
        s = []
        for x in range(5):
            d = get_dict_from_json(f"{EXP_DIR}/metrics/subsample/metrics_{type}_{exp}_ref_{x}.json")
            s.append(d[value_name])

        ddf["exps"].append(exp)
        ddf["types"].append(type.upper())
        ddf[value_name].append(sum(s)/len(s))
        relative_stdevs.append(stdev(s)/(sum(s)/len(s))*100)
        if exp == 10000:
            print(sum(s)/len(s))
print("Mean relative stdev:", sum(relative_stdevs)/len(relative_stdevs),"%")


# Sample data
df = pd.DataFrame({
    "category": ddf["exps"],
    "group":    ddf["types"],
    "value":    ddf[value_name]
})

df['value_label'] = df['value'].apply(time_label)

plot = (
    ggplot(df, aes(x='category', y='value', color='group')) +
    geom_line(size=2) +
    geom_point(size=3) +
    # Add markers for capped values
    geom_text(
        mapping=aes(label='value_label'),
        nudge_y=2,
        size=8,
        fontweight="semibold",
        va='bottom',
        color="black"
    ) +
    scale_color_manual(palette_3) +
    theme_light() +
    scale_x_log10(breaks=exps) +
    scale_y_continuous(labels=lambda x: [time_label(value) for value in x]) +
    labs(x='h (logscale)', y='π-computation time', fill="Index", color="Index")
)

#plot.show()
save_as_pdf_pages([plot + theme(figure_size=FIG_SIZE)], "./figures/used/permutation_time_vs_type_x_subsample.pdf")
