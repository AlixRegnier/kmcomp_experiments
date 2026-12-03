from utils import *
from plotnine import *
import pandas as pd

indexes = ["ecoli", "senterica", "humangut"]

exps = []
category = []
group = []
value = []

for index in indexes:
    d = get_dict_from_json(f"{EXP_DIR}/metrics/subsample/{index}_size.json")

    for exp in d.keys() - {"100"}:
        category.append(int(exp))
        group.append(index.upper())
        value.append(d[exp])

    exps = list(map(int, sorted(d.keys())))


# Sample data
df = pd.DataFrame({
    "category": category,
    "group":    group,
    "value":    value
})

plot = (
    ggplot(df, aes(x='category', y='value', color='group')) +
    geom_line(size=2) +
    geom_point(size=3) +
    scale_color_manual(palette_3) +
    theme_light() +
    scale_x_log10(breaks=exps) +
    scale_y_continuous(labels=lambda x: [MEGA_label(val, unit=False) for val in x]) + 
    facet_wrap("group", ncol=1, scales="free_y") +
    labs(x='h (logscale)', y='π-compressed size (MiB)', fill="Index", color="Index")
)

#plot.show()
save_as_pdf_pages([plot + theme(figure_size=FIG_SIZE)], "./figures/used/compressed_size_vs_type_x_subsample.pdf")