from utils import *
from plotnine import *
import pandas as pd

exps = ["compressed", "π-compressed"]
indexes = ["ecoli", "senterica", "humangut"]

values = { index : get_dict_from_json(f"{EXP_DIR}/tmp_dir/picompression/size_{index}_64kb.json") for index in indexes }

compression_time = {}
picompression_time = {}


for index in indexes:
    d = get_dict_from_json(f"{EXP_DIR}/usage/picompression/usage_compression_{index}_64kb.json")
    compression_time[index] = d["time(s)"]

    d = get_dict_from_json(f"{EXP_DIR}/usage/picompression/usage_picompression_{index}_64kb.json")
    picompression_time[index] = d["time(s)"]


#Without permutation
for index in indexes:
    values[index]["saved_bits_s_compressed"] = (values[index]["raw"] - values[index]["compressed"]) / (compression_time[index])

    #With permutation
    values[index]["saved_bits_s_picompressed"] = (values[index]["raw"] - values[index]["picompressed"]) / (picompression_time[index])

group = [ index for index in indexes for _ in range(len(exps))]
value = [ values[index][k] for index in indexes for k in ["saved_bits_s_compressed", "saved_bits_s_picompressed"]]

# Saved bits
df = pd.DataFrame({
    "category": exps*len(indexes),
    "category_order": [*range(len(exps))]*len(indexes),
    "group":    group,
    "value":    value
})

df['value'] = df['value'].apply(lambda x: x/1024/1024) #Mega
df['value_label'] = df['value'].apply(lambda x: decimals(x, 1, "MB/s"))

plot = (
    ggplot(df, aes(x='reorder(category, category_order)', y='value', fill='group')) +
    geom_col(position="dodge") +
    geom_text(
        mapping=aes(label='value_label'),
        position=position_dodge(width=0.9),
        size=7,
        fontweight="semibold",
        va='bottom'
    ) +
    scale_fill_manual(palette_3) +
    theme_light() +
    theme(axis_text_x=element_text(rotation=12)) + 
    scale_y_continuous() +#labels=lambda x: [decimals(val, 1, "MB/s") for val in x]) + 
    facet_wrap("group", ncol=3, scales="free_y") +
    labs(x='Experiment', y='Saved MiB/s', fill="Index", color="Index")
)

#plot.show()
save_as_pdf_pages([plot + theme(figure_size=FIG_SIZE)], "./figures/saved_bits_s_vs_type_x_exp.pdf")


compression = { index : {} for index in indexes }
picompression = { index : {} for index in indexes }


for index in indexes:
    #Get fulltime
    d = get_dict_from_json(f"{EXP_DIR}/usage/picompression/usage_compression_{index}_64kb.json")
    compression[index]["fulltime"] = d["time(s)"]

    d = get_dict_from_json(f"{EXP_DIR}/usage/picompression/usage_picompression_{index}_64kb.json")
    picompression[index]["fulltime"] = d["time(s)"]

    #Average picompression steps time
    p = 0 #permutation
    r = 0 #reordering
    c = 0 #compression (pi)
    #o = 0 #other

    single_compression = 0

    for i in range(5):
        d = get_dict_from_json(f"{EXP_DIR}/usage/compression/{index}_{i}.json")
        single_compression += d["time(s)"]

    for i in range(5):
        d = get_dict_from_json(f"{EXP_DIR}/metrics/epsilon/metrics_{index}_s10000_e10_ref_{i}.json")
        p += d["3_time_permutation(s)"]
        r += d["3_time_reorder(s)"]
        c += d["3_time_compression(s)"]

        d = get_dict_from_json(f"{EXP_DIR}/usage/epsilon/{index}_s10000_e10_ref_{i}.json")
        #o += d["time(s)"] #fulltime

    picompression[index]["π-compute"] = p / 5
    picompression[index]["reorder"] = r / 5
    picompression[index]["compression"] = c / 5
    #picompression[index]["other"] = max(0, o / 5 - (p+r+c) / 5) #fulltime - steps_total_time

    ratio_reorder = picompression[index]["reorder"] / (picompression[index]["reorder"] + picompression[index]["compression"])
    ratio_compression = picompression[index]["compression"] / (picompression[index]["reorder"] + picompression[index]["compression"])

    picompression[index]["step_π-compute"] = picompression[index]["π-compute"]
    picompression[index]["step_reorder"] = (picompression[index]["fulltime"] - picompression[index]["π-compute"]) * ratio_reorder
    picompression[index]["step_compression"] = (picompression[index]["fulltime"] - picompression[index]["π-compute"]) * ratio_compression

    compression[index]["compression"] = single_compression / 5

facet = []
bar = []
segment = []
value = []

for index in indexes:
    facet.append(index.upper())
    bar.append("compressed")
    segment.append("compression")
    value.append(compression[index]["fulltime"])

    for step in ["π-compute", "reorder", "compression"]:#, "other"]:
        facet.append(index.upper())
        bar.append("π-compressed")
        segment.append(step)
        value.append(picompression[index][f"step_{step}"])

df = pd.DataFrame({
    "facet": facet,
    "bar":   bar,
    "segment": segment,
    "value": value
})

df['value_label'] = df['value'].apply(lambda x: decimals(x, 2, "s"))

# Plot
p = (
    ggplot(df, aes(x="bar", y="value", fill="segment"))
    + geom_col()
    + geom_text(
        aes(label="value_label"),
        position=position_stack(vjust=0.5),
        fontweight="semibold",
        size=8
    )
    + scale_y_continuous(labels=lambda x: [time_label(val) for val in x])
    + facet_wrap("~facet", ncol=3, scales="free_y")
    + theme_light()
    + theme(axis_text_x=element_text(rotation=12))
    + labs(
        x="Experiment",
        y="Step time (s)",
        fill="Step"
    )
)

save_as_pdf_pages([p + theme(figure_size=FIG_SIZE)], "./figures/used/step_time_vs_type_x_exp.pdf")


facet = []
bar = []
segment = []
value = []

for index in indexes:
    facet.append(index.upper())
    bar.append("compressed")
    segment.append("compression")
    value.append(compression[index]["compression"])

    for step in ["π-compute", "reorder", "compression"]:#, "other"]:
        facet.append(index.upper())
        bar.append("π-compressed")
        segment.append(step)
        value.append(picompression[index][step])

df = pd.DataFrame({
    "facet": facet,
    "bar":   bar,
    "segment": segment,
    "value": value
})

df['value_label'] = df['value'].apply(lambda x: decimals(x, 2, "s"))

# Plot
p = (
    ggplot(df, aes(x="bar", y="value", fill="segment"))
    + geom_col()
    + geom_text(
        aes(label="value_label"),
        position=position_stack(vjust=0.5),
        fontweight="semibold",
        size=8
    )
    + scale_y_continuous(labels=lambda x: [time_label(val) for val in x])
    + facet_wrap("~facet", ncol=3, scales="free_y")
    + theme_light()
    + theme(axis_text_x=element_text(rotation=12))
    + labs(
        x="Experiment",
        y="Step time (s)",
        fill="Step"
    )
)

save_as_pdf_pages([p + theme(figure_size=FIG_SIZE)], "./figures/step_time_vs_type_x_exp_single.pdf")
