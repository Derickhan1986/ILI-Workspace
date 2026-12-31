"""ILI Tool SDK 1.1, manifest protocol 1.0. No UI or database dependency."""
# Copyright 2026 Derick (Dong Han) · GitHub @Derickhan1986

import json
import math
import sys
import warnings
from numbers import Integral, Real
from pathlib import Path

if __package__:
    from .field_rules import UnknownFieldError as UnknownFieldError
    from .field_rules import (
        catalog,
        unknown,
        validate_fields,
        validate_table,
    )
else:
    from field_rules import UnknownFieldError as UnknownFieldError
    from field_rules import (
        catalog,
        unknown,
        validate_fields,
        validate_table,
    )


def send(**event):
    print(json.dumps(event, allow_nan=False), file=sys.__stdout__, flush=True)


def _names(names):
    if names is None:
        return ()
    if (not isinstance(names, (list, tuple)) or not all(isinstance(n, str) and n.strip() for n in names)
            or len({n.casefold() for n in names}) != len(names)):
        raise ValueError("Expected distinct custom field names.")
    return tuple(names)


class Data:
    def __init__(self, custom_fields=()):
        self.cache = {}
        self._custom = {(m["source_id"], m["name"].casefold()): m for m in custom_fields}

    def list_custom_fields(self):
        """One entry per source and mapped name in the current ILI."""
        return [dict(info) for info in self._custom.values()]

    def get_table(self, name, start=None, end=None, custom_fields=None):
        validate_table(name)
        import pandas as pd

        names = _names(custom_fields)
        key = (name, start, end, names)
        if key not in self.cache:
            send(request=name, start=start, end=end, custom_fields=names)
            reply = self.receive()
            if "error" in reply:
                raise ValueError(reply["error"])
            df = pd.DataFrame(reply["rows"], columns=reply["columns"])
            for field in names:
                for prefix in ("Custom: ", "Unit: "):
                    col = prefix + field
                    index = reply["columns"].index(col)
                    df[col] = pd.Series([r[index] for r in reply["rows"]], dtype=object)
            if start is None and end is None:
                self.cache[key] = df
            else:
                return df
        return self.cache[key].copy()

    def get_imu(self, start=None, end=None, custom_fields=None):
        return self.get_table("IMU", start, end, custom_fields)

    def get_continuous_strain(self, start=None, end=None, custom_fields=None):
        return self.get_table("Continuous_Strain", start, end, custom_fields)

    def nearby(self, tables, x, distance):
        import pandas as pd

        if x is None or distance < 0:
            raise ValueError("Need a station and a nonnegative distance")
        frames = []
        for table in tables:
            df = self.get_table(table)
            if df.empty:
                continue

            def col(*keys):
                s = pd.Series(float("nan"), index=df.index)
                for key in keys:
                    if key in df:
                        s = s.fillna(pd.to_numeric(df[key], errors="coerce"))
                return s

            a = col(
                "Start_m", "Start", "Distance", "Peak", "Movement_Peak", "Change_Station", "GW_Distance_m"
            )
            b = col("End_m", "End", "End_Distance").fillna(a)
            if table in ("Deformation", "Crack", "Metal_Loss"):
                delta = col("Length").fillna(0) / 1000
                b = a + delta * df.Anchor.map({"Start": 1, "Center": 0.5}).fillna(0)
                a = a - delta * df.Anchor.map({"End": 1, "Center": 0.5}).fillna(0)
            frames.append(df.loc[(a <= x + distance) & (b >= x - distance)].assign(Entity=table))
        return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


class Target:
    def __init__(self, record, data, validation="warn"):
        self._validation = validation
        self._token = record["token"]
        self.entity = record["entity"]
        self.fields = record["fields"]
        self.id = record["label"]
        self.station = record["station"]
        self._data = data
        self._source_id = record.get("source_id")
        self._custom = {k.casefold(): v for k, v in record.get("custom", {}).items()}

    def get_custom(self, name, default=None):
        """Unconverted value from this exact source row. No inheritance."""
        value = self._custom.get(name.casefold())
        return default if value is None else value

    def custom_unit(self, name):
        return self._data._custom.get((self._source_id, name.casefold()), {}).get("unit")

    @property
    def ref(self):
        """Opaque reference scoped to this invocation. Never join on display labels."""
        return self._token

    def field_status(self, name):
        if name in self.fields:
            return "missing" if self.fields[name] is None else "available"
        return "unavailable" if name in catalog()["target_fields"] else "unknown"

    def get(self, name, default=None):
        if name in self.fields:
            return self.fields[name]
        if self.field_status(name) == "unknown":
            error = unknown(name, catalog()["target_fields"])
            if self._validation == "strict":
                raise error
            warnings.warn(str(error), UserWarning, stacklevel=2)
        return default

    def get_joint(self):
        return {k[6:]: v for k, v in self.fields.items() if k.startswith("Joint.")}

    def get_related_features(self, distance=20):
        df = self._data.nearby(["Deformation", "Metal_Loss", "Crack"], self.station, distance)
        if not df.empty and self.get("Feature.ID_Key") is not None:
            df = df.loc[~((df.Entity == self.entity) & (df.ID_Key == self.get("Feature.ID_Key")))]
        return df

    def get_related_events(self, distance=20):
        return self._data.nearby(
            [
                "Bend",
                "Landmark",
                "Context_Events",
                "Bending_Strain",
                "GW_Strain",
                "Pipeline_Movement",
                "Repair",
            ],
            self.station,
            distance,
        )

    def get_cluster_members(self):
        df = self._data.get_table("Metal_Loss")
        key = self.get("Metal_Loss.ID_Key")
        return df.loc[df.Parent_Ref == key] if key is not None else df.iloc[:0]


class Context:
    def __init__(self, job, folder):
        self.pipeline = job["pipeline"]
        self.ili = job["ili"]
        self.client = job["client"]
        self.scope = job["scope"]
        self.data = Data(job.get("custom_fields", ()))
        self.field_validation = job.get("field_validation", "warn")
        self.targets = [Target(item, self.data, self.field_validation) for item in job["targets"]]
        self._by_ref = {t.ref: t for t in self.targets}
        if len(self._by_ref) != len(self.targets):
            raise ValueError("Duplicate Target_Ref in input")
        self.count = len(self.targets)
        self._folder = folder

    def target_by_ref(self, ref):
        if not isinstance(ref, str) or ref not in self._by_ref:
            raise ValueError("Target_Ref is missing, foreign or expired")
        return self._by_ref[ref]

    def validate_fields(self, fields):
        return validate_fields(fields)

    def to_dataframe(self, fields=None, custom_fields=None):
        """One row per target, including Target_Ref. Never infer a key from the index."""
        import pandas as pd

        if fields is None:
            fields = sorted({k for t in self.targets for k in t.fields})
        else:
            fields = validate_fields(fields)
        columns = {"Target_Ref": [t.ref for t in self.targets]}
        for name in fields:
            values = [t.fields.get(name) for t in self.targets]
            kind = catalog()["target_fields"].get(name, {}).get("type")
            # Preserve nullable integers and booleans across DataFrame operations.
            if kind in ("INTEGER", "Boolean"):
                dtype = "Int64" if kind == "INTEGER" else "boolean"
                try:
                    values = pd.array(values, dtype=dtype)
                except (ValueError, TypeError, OverflowError):
                    values = pd.array(values, dtype=object)
            columns[name] = values
        for name in _names(custom_fields):
            columns["Custom: " + name] = pd.Series([t.get_custom(name) for t in self.targets], dtype=object)
            columns["Unit: " + name] = pd.Series([t.custom_unit(name) for t in self.targets], dtype=object)
        return pd.DataFrame(columns)

    def progress(self, done):
        send(progress=int(done))

    @property
    def cancelled(self):
        return (
            self._cancel.is_set()
            if hasattr(self, "_cancel")
            else bool(self._folder and (self._folder / "cancel").exists())
        )


class Results:
    def __init__(self, tool_id, context=None):
        self._id = tool_id
        self._context = context
        self._items = []

    def submit(self, target, method, result_name, value=None, assessment_status=None, result_folder=None):
        self._items.append(
            dict(
                token=target._token,
                Tool_ID=self._id,
                Method=method,
                Result_Name=result_name,
                Result_Value=value,
                Assessment_Status=assessment_status,
                Result_Folder=str(result_folder) if result_folder else None,
            )
        )

    def skip(self, target, reason="No update"):
        self._items.append(dict(token=target._token, update=False, reason=str(reason)))

    def submit_dataframe(self, frame, method=None):
        """Validate a long-format result frame in full before staging any of its rows."""
        import pandas as pd

        if not isinstance(frame, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame")
        if self._context is None:
            raise ValueError("Results needs an active Context")
        if not frame.columns.is_unique:
            raise ValueError("Duplicate output columns")
        required = {"Target_Ref", "Result_Name"}
        optional = {"Method", "Result_Value", "Assessment_Status", "Result_Folder", "Update", "Reason"}
        missing = required - set(frame.columns)
        extra = set(frame.columns) - required - optional
        if missing or extra:
            raise ValueError(f"Missing columns {missing}, unsupported columns {extra}")
        if ("Method" in frame.columns) == (method is not None):
            raise ValueError("Supply either method= or a Method column")
        seen = {(r["token"], r["Method"], r["Result_Name"]) for r in self._items if "Method" in r}
        staged = Results(self._id, self._context)

        def scalar(v):
            if not pd.api.types.is_scalar(v) and not isinstance(v, Path):
                raise ValueError("Expected a scalar cell")
            if isinstance(v, Path):
                return str(v)
            if pd.isna(v):
                return None
            return v.item() if hasattr(v, "item") else v

        def text(v):
            return isinstance(v, str) and v.strip() and "\x00" not in v

        for n, row in enumerate(frame.itertuples(index=False, name=None), 1):
            try:
                r = {k: scalar(v) for k, v in zip(frame.columns, row)}
                t = self._context.target_by_ref(r["Target_Ref"])
                update = r.get("Update", True)
                if type(update) is not bool:
                    raise ValueError("Update must be True or False")
                if not update:
                    staged.skip(t, r.get("Reason") or "No update")
                    continue
                m = r.get("Method", method)
                name = r["Result_Name"]
                if not text(m) or not text(name):
                    raise ValueError("Method and Result_Name are required")
                key = (t.ref, m, name)
                if key in seen:
                    raise ValueError("Duplicate result for target and method")
                seen.add(key)
                v = r.get("Result_Value")
                status = r.get("Assessment_Status")
                folder = r.get("Result_Folder")
                if v is not None:
                    if isinstance(v, bool) or not isinstance(v, Real) or not math.isfinite(v):
                        raise ValueError("Result_Value must be a finite number")
                    v = int(v) if isinstance(v, Integral) else float(v)
                if status is not None and not text(status):
                    raise ValueError("Invalid Assessment_Status")
                if folder is not None and (not text(folder) or not Path(folder).is_absolute()):
                    raise ValueError("Result_Folder must be absolute")
                if v is None and not status and not folder:
                    raise ValueError("Empty result")
                staged.submit(t, m, name, v, status, folder)
            except (ValueError, TypeError, OverflowError) as exc:
                raise ValueError(f"Result row {n}: {exc}") from exc
        self._items.extend(staged._items)
