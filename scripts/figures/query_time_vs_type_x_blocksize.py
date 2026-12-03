from utils import *
from plotnine import *
import pandas as pd
from statistics import stdev

BLOCKSIZE = [32, 64, 128, 256, 512, 1024, 2048, 4096, 8192]
STR_BLOCKSIZE = ["32 KB", "64 KB", "128 KB", "256 KB", "512 KB", "1 MB", "2 MB", "4 MB", "8 MB"]

value_name = "time(s)"

indexes = ["ecoli", "senterica", "humangut"]

ddf = { "blocksize": [], "querysize": [], "shape": [], "color": [], "value": [], "curve": [] }

DICT_BSIZE = dict(zip(BLOCKSIZE, STR_BLOCKSIZE))
relative_stdevs = []
for index in indexes:
    for bsize in BLOCKSIZE:
        for qsize in [150, 150000]:
            s_uncompressed = []
            s = []
            for x in range(20):
                d_uncompressed = get_dict_from_json(f"{EXP_DIR}/usage/query_kmindex/{index}_query2_f{qsize}_32_{x}_uncompressed.json") #32 is equivalent for uncompressed
                s_uncompressed.append(d_uncompressed[value_name])

                d = get_dict_from_json(f"{EXP_DIR}/usage/query_kmindex/{index}_query2_f{qsize}_{bsize}_{x}.json")
                s.append(d[value_name])

            #π-compressed
            ddf["blocksize"].append(bsize)
            ddf["querysize"].append(qsize)
            ddf["shape"].append("π-compressed")
            ddf["color"].append(index.upper())
            ddf["value"].append(sum(s)/len(s))
            ddf["curve"].append(f"{index}_{qsize}")
            relative_stdevs.append(stdev(s)/(sum(s)/len(s))*100)

            #Not compressed
            ddf["blocksize"].append(bsize)
            ddf["querysize"].append(qsize)
            ddf["shape"].append("not compressed")
            ddf["color"].append(index.upper())
            ddf["value"].append(sum(s_uncompressed)/len(s_uncompressed))
            ddf["curve"].append(f"{index}_{qsize}_uncompressed")
            relative_stdevs.append(stdev(s_uncompressed)/(sum(s_uncompressed)/len(s_uncompressed))*100)

print("Mean stdev:", sum(relative_stdevs)/len(relative_stdevs), "%")

# Sample data
df = pd.DataFrame(ddf)

df['value_label'] = df['value'].apply(time_label)
df['querysize'] = df['querysize'].apply(str)


plot = (
    ggplot(df, aes(x='blocksize', y='value', color='color', shape="shape", group="curve", linetype="querysize")) +
    geom_line(size=1) +
    geom_point(size=3) +
    geom_text(
        mapping=aes(label='value_label'),
        size=8,
        fontweight="semibold",
        va='bottom',
        color="black"
    ) +
    scale_shape_manual(values=['^', 'o']) +
    scale_color_manual(palette_3) +
    theme_light() +
    scale_x_log10(breaks=BLOCKSIZE, labels=STR_BLOCKSIZE) +
    scale_y_log10(labels=lambda x: [time_label(val) for val in x]) + 
    facet_wrap("color", ncol=1, scales="free_y") +
    labs(x='Block size (logscale)', y='Query time (s, logscale)', fill="Index", color="Index", shape="Compression", linetype="Query size")
)

#plot.show()
save_as_pdf_pages([plot + theme(figure_size=FIG_SIZE)], "./figures/used/query_time_vs_type_x_blocksize.pdf")
