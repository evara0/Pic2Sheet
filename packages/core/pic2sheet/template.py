from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Label = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=128, pattern=r"^[^\x00-\x1f]+$"
    ),
]
META = ("来源图片", "状态", "原因")


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Anchor(StrictModel):
    method: Literal["anchor"]
    keywords: list[Label] = Field(min_length=1, max_length=32)
    direction: Literal["right"] = "right"


class Column(StrictModel):
    id: Label
    name: Label
    type: Literal["text"] = "text"
    source: Literal["ocr", "filename"]
    extract: Anchor | None = None
    required: bool = False

    @model_validator(mode="after")
    def check_extractor(self):
        if (self.source == "ocr") != (self.extract is not None):
            raise ValueError("只有 OCR 列必须指定 extract，文件名列请省略")
        return self


class Template(StrictModel):
    schema_version: Literal["1.0"]
    name: Label
    row_mode: Literal["one_image_one_row"]
    fields: list[Column] = Field(min_length=1, max_length=128)

    @model_validator(mode="after")
    def check_columns(self):
        if len({f.id for f in self.fields}) != len(self.fields):
            raise ValueError("字段 ID 重复")
        names = [f.name for f in self.fields]
        if len(set(names).union(META)) != len(names) + len(META):
            raise ValueError("列名重复或与来源图片、状态、原因冲突")
        return self
