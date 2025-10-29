import matplotlib.pyplot as plt
import pandas as pd
import io

def plot_line(df, x_col, y_col, title=""):
    fig, ax = plt.subplots()
    ax.plot(df[x_col], df[y_col], marker='o')
    ax.set_title(title)
    ax.set_xlabel(x_col.capitalize())
    ax.set_ylabel(y_col.replace("_"," ").capitalize())
    plt.xticks(rotation=45)
    plt.tight_layout()
    return fig

def df_to_excel_bytes(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False)
    return output.getvalue()

