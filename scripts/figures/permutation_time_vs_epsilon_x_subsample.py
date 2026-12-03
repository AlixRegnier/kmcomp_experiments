from utils import *
from plotnine import *
import pandas as pd
from statistics import stdev

subsampling_sizes = [1000, 10000, 20000]
epsilons = [0, 1, 2, 3, 5, 10, 25, 50, 100, 500, 1000, 10000]

indexes = ["ecoli", "senterica", "humangut"]

category = []
group = []
value = []
shape = []

relative_stdevs = []
for epsilon in epsilons:
    for index in indexes:
        for size in subsampling_sizes:
            s = []
            for i in range(5):
                d = get_dict_from_json(f"{EXP_DIR}/metrics/epsilon/metrics_{index}_s{size}_e{epsilon}_ref_{i}.json")
                s.append(d["3_time_permutation(s)"])

            category.append(epsilon)
            value.append(sum(s)/len(s))
            if size == 10000 and (epsilon == 0 or epsilon == 10):
                print(index, "epsilon=", epsilon, sum(s)/len(s))
            shape.append(str(size))
            group.append(index.upper())
            relative_stdevs.append(stdev(s)/(sum(s)/len(s))*100)

print(f"Avg relative standard deviation: {sum(relative_stdevs)/len(relative_stdevs)}%")
# Sample data
df = pd.DataFrame({
    "category": category,
    "group":    group,
    "value":    value
})

df['value_label'] = df['value'].apply(time_label)

plot = (
    ggplot(df, aes(x='category', y='value', color='group', group="group+shape", shape="shape")) +
    geom_line(size=1) +
    geom_point(size=3) +
    scale_shape_manual(values=['^', 'o', '+']) + 
    scale_color_manual(palette_3) +
    theme_light() +
    scale_x_log10(breaks=epsilons) +
    scale_y_continuous(labels=lambda x: [time_label(val) for val in x]) + 
    coord_cartesian(ylim=(0, None)) +
    facet_wrap("group", ncol=1, scales="free_y") +
    labs(x='ε (logscale)', y='π-computation time (s)', fill="Index", color="Index", shape="h")
)

#plot.show()
save_as_pdf_pages([plot + theme(figure_size=FIG_SIZE)], "./figures/used/permutation_time_vs_epsilon_x_subsample.pdf")