from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Literal, Optional, Union

# --- STRICT BASE MODEL ---
class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

# --- MARKS ---
class Mark(StrictModel):
    type: Literal["bold", "italic", "underline", "code", "highlight", "link", "superscript", "subscript"]

# --- TEXT NODE ---
class TextNode(StrictModel):
    type: Literal["text"]
    text: str
    marks: Optional[List[Mark]] = None

# --- IMAGE NODE ---
class ImageAttrs(StrictModel):
    src: str
    alt: Optional[str] = None

class ImageNode(StrictModel):
    type: Literal["image"]
    attrs: ImageAttrs

# --- CHEMISTRY NODES (Keep these for diagrams) ---
class MoleculeAttrs(StrictModel):
    smiles: str
    caption: Optional[str] = None

class MoleculeNode(StrictModel):
    type: Literal["moleculeDiagram"]
    attrs: MoleculeAttrs

class ReactionAttrs(StrictModel):
    reactionSmiles: str
    reagents: Optional[str] = None
    conditions: Optional[str] = None
    yieldText: Optional[str] = None

class ReactionNode(StrictModel):
    type: Literal["reactionDiagram"]
    attrs: ReactionAttrs

# --- HEADING NODE ---
class HeadingAttrs(StrictModel):
    level: int

class HeadingNode(StrictModel):
    type: Literal["heading"]
    attrs: HeadingAttrs
    content: List[TextNode]

# --- CODE BLOCK ---
class CodeBlockNode(StrictModel):
    type: Literal["codeBlock"]
    content: List[TextNode]

# --- HORIZONTAL RULE ---
class HorizontalRuleNode(StrictModel):
    type: Literal["horizontalRule"]

# --- PARAGRAPH NODE ---
class ParagraphNode(StrictModel):
    type: Literal["paragraph"]
    content: Optional[List[Union[TextNode, ImageNode]]] = Field(default_factory=list)

# --- LISTS ---
class ListItemNode(StrictModel):
    type: Literal["listItem"]
    content: List[ParagraphNode]

class BulletList(StrictModel):
    type: Literal["bulletList"]
    content: List[ListItemNode]

class OrderedListAttrs(StrictModel):
    start: Optional[int] = None

class OrderedList(StrictModel):
    type: Literal["orderedList"]
    attrs: Optional[OrderedListAttrs] = None
    content: List[ListItemNode]

# --- TABLES ---
class TableCell(StrictModel):
    type: Literal["tableCell", "tableHeader"]
    content: List[ParagraphNode]

class TableRow(StrictModel):
    type: Literal["tableRow"]
    content: List[TableCell]

class TableNode(StrictModel):
    type: Literal["table"]
    content: List[TableRow]

# --- ROOT DOC ---
BlockContent = Union[
    ParagraphNode,
    HeadingNode,
    CodeBlockNode,
    MoleculeNode,
    ReactionNode,
    BulletList,
    OrderedList,
    TableNode,
    HorizontalRuleNode
]

class TiptapDoc(StrictModel):
    type: Literal["doc"]
    content: List[BlockContent]

# --- METADATA ---
class Metadata(StrictModel):
    difficulty: Literal["easy", "medium", "hard"]
    marks: int
    slug: str
    exam_appearances: List[str]
    tags: List[str]
    topic: str

# --- SINGLE QUESTION OUTPUT ---
class QuestionObject(StrictModel):
    question: TiptapDoc
    answer: TiptapDoc
    metadata: Metadata

# --- BATCH RESPONSE (for multiple questions) ---
class BatchResponse(StrictModel):
    questions: List[QuestionObject]

# --- REBUILD MODELS ---
HeadingNode.model_rebuild()
CodeBlockNode.model_rebuild()
BulletList.model_rebuild()
OrderedList.model_rebuild()
TableNode.model_rebuild()
