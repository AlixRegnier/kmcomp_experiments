from utils import *
from plotnine import *
import pandas as pd
from statistics import stdev

exps = ["exp_bitpacking", "v0.2"]
exps_pretty = dict(zip(exps, ["Bitpacking", "Double\nbit matrix\ntransposition"]))
indexes = ["ecoli", "senterica", "humangut"]
value_name = "3_time_reorder(s)"

ddf = {"exps": [], "exps_pretty": [], "types": [], value_name: [] }

relative_stdevs = []
for exp in exps:
    for index in indexes:
        s = []
        for x in range(10):
            d = get_dict_from_json(f"{EXP_DIR}/metrics/reorder/metrics_{index}_{exp}_{x}.json")
            s.append(d[value_name])

        ddf["exps"].append(exp)
        ddf["exps_pretty"].append(exps_pretty[exp])
        ddf["types"].append(index.upper())
        ddf[value_name].append(sum(s)/len(s))
        relative_stdevs.append(stdev(s)/(sum(s)/len(s))*100)
        print(sum(s)/len(s))

print("Mean relative stdev:", sum(relative_stdevs)/len(relative_stdevs) , "%")

# Sample data
df = pd.DataFrame({
    "category": ddf["exps_pretty"],
    "category_order": [*range(len(ddf["exps"]))],
    "group":    ddf["types"],
    "value":    ddf[value_name]
})

df['value_label'] = df['value'].apply(time_label)

plot = (
    ggplot(df, aes(x='reorder(category, category_order)', y='value', fill='group')) +
    geom_col(position='dodge') +
    # Add markers for capped values
    geom_text(
        mapping=aes(label='value_label'),
        position=position_dodge(width=0.9),
        size=8,
        fontweight="semibold",
        va='bottom'
    ) +
    scale_fill_manual(palette_3) +
    theme_light() +
    #theme(axis_text_x=element_text(rotation=23, hjust=1)) + 
    facet_wrap("group", ncol=3, scales="free_y") +
    labs(x='Column reordering method', y='Reordering time (s)', fill="Index", color="Index")
)

save_as_pdf_pages([plot + theme(figure_size=FIG_SIZE)], "./figures/reorder_time_vs_type_x_exp.pdf")