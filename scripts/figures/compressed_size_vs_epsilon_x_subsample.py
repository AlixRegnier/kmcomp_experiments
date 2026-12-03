from utils import *
from plotnine import *
import pandas as pd

subsampling_sizes = [1000, 10000, 20000]
epsilons = [0, 1, 2, 3, 5, 10, 25, 50, 100, 500, 1000, 10000]

indexes = ["ecoli", "senterica", "humangut"]

category = []
group = []
value = []
shape = []

i = 0
relative_stdevs = []
for index in indexes:
    for size in subsampling_sizes:
        d = get_dict_from_json(f"{EXP_DIR}/metrics/epsilon/{index}_s{size}_size.json")

        for epsilon in epsilons:
            category.append(epsilon)
            value.append(d[str(epsilon)])
            shape.append(str(size))
            group.append(index.upper())

# Sample data
df = pd.DataFrame({
    "category": category,
    "group":    group,
    "value":    value
})

plot = (
    ggplot(df, aes(x='category', y='value', color='group', group="group+shape", shape="shape")) +
    geom_line(size=1) +
    geom_point(size=3) +
    scale_shape_manual(values=['^', 'o', '+']) + 
    scale_color_manual(palette_3) +
    theme_light() +
    scale_x_log10(breaks=epsilons) +
    scale_y_continuous(labels=lambda x: [MEGA_label(val, unit=False) for val in x]) + 
    #coord_cartesian(ylim=(0, None)) +
    facet_wrap("group", ncol=1, scales="free_y") +
    labs(x='ε (logscale)', y='π-compressed size (MiB)', fill="Index", color="Index", shape="h")
)

#plot.show()
save_as_pdf_pages([plot + theme(figure_size=FIG_SIZE)], "./figures/used/compressed_size_vs_epsilon_x_subsample.pdf")