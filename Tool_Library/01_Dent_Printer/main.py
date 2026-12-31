"""One result per target. The output index is deliberately irrelevant."""


def run(context, results):
    data = context.to_dataframe(["Feature.Feature_ID", "Feature.Length"])
    print("Feature ID      Length (mm)")
    for ref, label, length in data.itertuples(index=False, name=None):
        if context.cancelled:
            return False
        print(f"{str(label):<14}  {length}")
    out = data[["Target_Ref"]].copy()
    out["Result_Name"] = "Dent Length (mm)"
    out["Result_Value"] = data["Feature.Length"]
    out["Update"] = data["Feature.Length"].notna()
    out["Reason"] = "Length not supplied"
    results.submit_dataframe(out, method="Direct Read")
    context.progress(context.count)
