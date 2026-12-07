"""
Helper functions for reading and writing .ini settings files.

The reasoning for having a custom implementation rather than using tomllib is:
* To have a writer as well as a reader
* To be able to read and preserve comments when overwriting an existing settings file
* To be able to partially handle non-unicode / corrupted files

This is not a complete .toml implementation, it does not handle:
* Nested tables
* Array tables
* `table.value` syntax outside of table headings
"""
from typing import Callable, Iterable
import os
from dataclasses import dataclass, field
import enum
from logging import Logger


@dataclass(slots=True)
class FieldInfo:
    name: str = ''
    value: int | bool | float | str | None = None
    line_number: int = -1
    pre_comments: list[str] = field(default_factory=list)
    line_comment: str = ''


@dataclass(slots=True)
class HeadingInfo:
    name: str = ''
    fields: dict[str, FieldInfo] = field(default_factory=dict)
    line_number: int = -1
    pre_comments: list[str] = field(default_factory=list)
    line_comment: str = ''


class ValueField(enum.Enum):
    INT = enum.auto()
    BOOL = enum.auto()
    FLOAT = enum.auto()
    STRING = enum.auto()


# heading name -> [value name -> value type]
IniSchema = dict[str, dict[str, ValueField]]


class Reader:
    def __init__(self, data: str) -> None:
        self.data = data
        self.index = 0
        self.line_number = 1

    def eof(self) -> bool:
        return self.index >= len(self.data)

    def _advance(self) -> None:
        if self.data[self.index] == '\n':
            self.line_number += 1
        self.index += 1

    def peek(self) -> str:
        if self.eof():
            return ''
        return self.data[self.index]

    def next(self) -> str:
        if self.eof():
            return ''
        result = self.data[self.index]
        self._advance()
        return result

    def eat_whitespace(self) -> None:
        start_index = self.index
        while self.peek().isspace() and self.peek() != '\n':
            self._advance()

    def eat_until(self, chars: str) -> str:
        start_index = self.index
        while self.peek() not in chars:
            self._advance()
        return self.data[start_index:self.index]

    def eat_predicate(self, predicate: Callable[[str], bool]) -> str:
        start_index = self.index
        next_char = self.peek()
        while next_char and predicate(next_char):
            self._advance()
            next_char = self.peek()
        return self.data[start_index:self.index]

    def eat_until_whitespace(self) -> str:
        start_index = self.index
        next_char = self.peek()
        while next_char and not next_char.isspace():
            self._advance()
            next_char = self.peek()
        return self.data[start_index:self.index]


class TokenType(enum.Enum):
    COMMENT = enum.auto()
    NEWLINE = enum.auto()
    IDENTIFIER = enum.auto()
    TABLE_HEADING = enum.auto()
    STRING = enum.auto()
    NUMBER = enum.auto()
    EQUALS = enum.auto()
    BOOLEAN = enum.auto()
    INVALID = enum.auto()
    EOF = enum.auto()


@dataclass(slots=True)
class Token:
    type: TokenType
    start_position: int
    line_number: int
    data: str


def tokenize(filename: str, content: str, logger: Logger) -> list[Token]:
    reader = Reader(content)
    tokens: list[Token] = []
    while not reader.eof():
        reader.eat_whitespace()
        if reader.eof():
            break
        start_pos = reader.index
        line_number = reader.line_number
        next_char = reader.next()
        if next_char == '#':
            token_content = reader.eat_until('\n')
            tokens.append(Token(TokenType.COMMENT, start_pos, line_number, '#' + token_content))
        elif next_char == '\n':
            tokens.append(Token(TokenType.NEWLINE, start_pos, line_number, next_char))
        elif next_char == '[':
            token_content = reader.eat_until(']\n')
            next_char = reader.peek()
            if next_char != ']':
                logger.error(f"file {filename} line {line_number}:\nUnknown syntax: unclosed '['")
                continue
            reader.next()
            tokens.append(Token(TokenType.TABLE_HEADING, start_pos, line_number, '[' + token_content + ']'))
        elif next_char == '=':
            tokens.append(Token(TokenType.EQUALS, start_pos, line_number, next_char))
        elif next_char == '"':
            string_char_predicate = lambda char: char not in "\n\"\\"
            token_content = reader.eat_predicate(string_char_predicate)
            next_char = reader.peek()
            while next_char == '\\':
                reader.next()
                next_char = reader.peek()
                if next_char == 'n':
                    token_content += '\n'
                    reader.next()
                elif next_char == '"':
                    token_content += '"'
                    reader.next()
                elif next_char == '\\':
                    token_content += '\\'
                    reader.next()
                else:
                    token_content += '\\'
                token_content += reader.eat_predicate(string_char_predicate)
                next_char = reader.peek()
            if next_char != '"':
                logger.error(f"file {filename} line {line_number}:\nUnknown syntax: unclosed quotation mark (was {next_char!r} in token {token_content!r})")
                tokens.append(Token(TokenType.INVALID, start_pos, line_number, '"' + token_content))
                continue
            reader.next()
            tokens.append(Token(TokenType.STRING, start_pos, line_number, token_content))
        elif next_char.isnumeric() or next_char in '.-+':
            token_content = next_char + reader.eat_predicate(
                lambda x: (ord(x) >= ord('0') and ord(x) <= ord('9'))
                or (ord(x) >= ord('a') and ord(x) <= ord('z'))
                or (ord(x) >= ord('A') and ord(x) <= ord('Z'))
                or x in '+-._'
            )
            tokens.append(Token(TokenType.NUMBER, start_pos, line_number, token_content))
        elif next_char.isidentifier():
            token_content = next_char + reader.eat_predicate(lambda x: x.isidentifier() or x.isnumeric())
            if token_content == 'true' or token_content == 'false':
                tokens.append(Token(TokenType.BOOLEAN, start_pos, line_number, token_content))
            else:
                tokens.append(Token(TokenType.IDENTIFIER, start_pos, line_number, token_content))
        else:
            logger.error(f"file {filename} line {line_number}:\nInvalid character: {next_char}")
    return tokens


def ini_sanitize_utf8(filename: str, raw_bytes: bytes, logger: Logger) -> str:
    raw_lines = raw_bytes.split(b'\n')
    lines = []
    for line_number, raw_line in enumerate(raw_lines, start=1):
        try:
            line = raw_line.rstrip(b'\r').decode('utf-8')
            lines.append(line)
        except UnicodeDecodeError as ex:
            logger.warning(f"file {filename} line {line_number}:\nInvalid utf-8, skipping line: {ex}")
    return '\n'.join(lines)


def ini_read_file(filename: str, logger: Logger) -> tuple[dict[str, HeadingInfo], list[str]]:
    # @assume filename exists
    with open(filename, 'rb') as fp:
        raw_bytes = fp.read()
    content = ini_sanitize_utf8(filename, raw_bytes, logger)
    return ini_read_file_contents(filename, content, logger)


def escape_token(token: str) -> str:
    return token.replace('\n', '<newline>')


class TokenReader:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.index = 0
        self.EOF_TOKEN = Token(TokenType.EOF, -1, tokens[-1].line_number if tokens else 1, "<eof>")

    def peek(self) -> Token:
        if self.index >= len(self.tokens):
            return self.EOF_TOKEN
        return self.tokens[self.index]

    def next(self) -> Token:
        if self.index >= len(self.tokens):
            return self.EOF_TOKEN
        result = self.tokens[self.index]
        self.index += 1
        return result

    def eat_until(self, token_type: TokenType) -> None:
        next_token = self.peek()
        while next_token.type != TokenType.EOF and next_token.type != token_type:
            self.index += 1
            next_token = self.peek()


def ini_read_file_contents(filename: str, content: str, logger: Logger) -> tuple[dict[str, HeadingInfo], list[str]]:
    tokens = tokenize(filename, content, logger)
    token_reader = TokenReader(tokens)

    headings: list[HeadingInfo] = []
    unassigned_comments: list[str] = []
    current_heading: HeadingInfo | None = None
    current_fields: list[FieldInfo] = []
    heading_to_fields: dict[str, list[FieldInfo]] = {}
    fresh_line = True
    while token_reader.index < len(tokens):
        token = token_reader.next()
        if token.type == TokenType.COMMENT:
            if current_fields and token.line_number == current_fields[-1].line_number:
                current_fields[-1].line_comment = token.data
            elif current_heading and token.line_number == current_heading.line_number:
                current_heading.line_comment = token.data
            else:
                unassigned_comments.append(token.data)
        elif token.type == TokenType.NEWLINE:
            fresh_line = True
        elif token.type == TokenType.TABLE_HEADING:
            if not fresh_line:
                logger.error(
                    f"file {filename} line {token.line_number}:\nUnexpected table heading; expected a newline"
                )
                continue
            fresh_line = False
            if current_heading:
                headings.append(current_heading)
                if current_fields:
                    heading_to_fields.setdefault(current_heading.name, []).extend(current_fields)
            current_heading = HeadingInfo(
                name=token.data[1:-1],
                line_number=token.line_number,
                pre_comments=unassigned_comments
            )
            current_fields = []
            unassigned_comments = []
        elif token.type == TokenType.IDENTIFIER:
            if not fresh_line:
                logger.error(
                    f"file {filename} line {token.line_number}:\nUnexpected identifier; expected a newline"
                )
                token_reader.eat_until(TokenType.NEWLINE)
                continue
            fresh_line = False
            second_token = token_reader.next()
            if second_token.type == TokenType.NEWLINE or second_token.type == TokenType.EOF:
                logger.error(
                    f"file {filename} line {token.line_number}:\nUnexpected newline, "
                    "expected an equal sign and a value."
                )
                fresh_line = True
                continue
            elif second_token.type != TokenType.EQUALS:
                logger.error(
                    f"file {filename} line {second_token.line_number}:\nUnexpected token "
                    f"'{escape_token(second_token.data)}', expected an equals sign."
                )
                token_reader.eat_until(TokenType.NEWLINE)
                continue
            third_token = token_reader.next()
            if third_token.type == TokenType.NEWLINE or third_token.type == TokenType.EOF:
                logger.error(
                    f"file {filename} line {token.line_number}:\nUnexpected newline, "
                    "expected a value."
                )
                fresh_line = True
                continue
            value: bool | int | str | float
            if third_token.type == TokenType.BOOLEAN:
                value = third_token.data == 'true'
            elif third_token.type == TokenType.NUMBER:
                try:
                    value = int(third_token.data)
                except ValueError:
                    try:
                        value = float(third_token.data)
                    except ValueError:
                        logger.error(
                            f"file {filename} line {third_token.line_number}:\nInvalid number format "
                            f"'{third_token.data}'"
                        )
                        continue
            elif third_token.type == TokenType.STRING:
                value = third_token.data
            else:
                logger.error(
                    f"file {filename} line {third_token.line_number}:\nUnexpected token "
                    f"'{escape_token(third_token.data)}'. Expected a value."
                )
                token_reader.eat_until(TokenType.NEWLINE)
                continue
            if not current_heading:
                logger.error(
                    f"file {filename} line {token.line_number}:\nValue appears outside of a heading."
                )
                continue
            current_fields.append(FieldInfo(token.data, value, token.line_number, unassigned_comments))
            unassigned_comments = []
        else:
            logger.error(
                f"file {filename} line {token.line_number}:\nUnexpected token "
                f"{escape_token(token.data)}, expected an identifier, comment, or table heading. "
                "Skipping processing"
            )
            token_reader.eat_until(TokenType.NEWLINE)
    if current_heading is not None:
        headings.append(current_heading)
        if current_fields:
            heading_to_fields.setdefault(current_heading.name, []).extend(current_fields)
    # Check if a heading name re-appeared
    result: dict[str, HeadingInfo] = {}
    for heading in headings:
        if heading.name in result:
            # result[heading.name].fields.extend(heading.fields)
            result[heading.name].pre_comments.extend(heading.pre_comments)
            result[heading.name].line_comment += heading.line_comment
        else:
            result[heading.name] = heading
    # Check if an item re-appeared
    for heading_name, fields in heading_to_fields.items():
        field_values: dict[str, FieldInfo] = {}
        for field in fields:
            if field.name in field_values:
                logger.error(
                    f"Re-definition of field {heading.name}.{field.name} "
                    f"on lines {field_values[field.name].line_number} and {field.line_number}. "
                    f"Using first value ({field_values[field.name].value})"
                )
            else:
                field_values[field.name] = field
        result[heading_name].fields = field_values
    return result, unassigned_comments


def _prepend_hashmark(potential_comment: str) -> str:
    if potential_comment.startswith('#'):
        return potential_comment
    else:
        return f'# {potential_comment}'


def _print_value(field: FieldInfo) -> str:
    if isinstance(field.value, bool):
        return 'true' if field.value else 'false'
    if isinstance(field.value, str):
        escaped_value = (
            field.value
            .replace('\\', '\\\\')
            .replace('\n', '\\n')
            .replace('\"', '\\\"')
        )
        return f'"{escaped_value}"'
    return str(field.value)


def ini_write_contents(content: dict[str, HeadingInfo], trailing_comments: Iterable[str] = ()) -> str:
    result_lines: list[str] = []
    for heading_name, heading in content.items():
        for comment_line in heading.pre_comments:
            result_lines.append(_prepend_hashmark(comment_line))
        line_comment = ''
        if heading.line_comment:
            line_comment = f'  {_prepend_hashmark(heading.line_comment)}'
        result_lines.append(f'[{heading_name}]{line_comment}')
        for field_name, field in heading.fields.items():
            for comment_line in field.pre_comments:
                result_lines.append(_prepend_hashmark(comment_line))
            line_comment = ''
            if field.line_comment:
                line_comment = f'  {_prepend_hashmark(field.line_comment)}'
            result_lines.append(f'{field_name} = {_print_value(field)}{line_comment}')
        result_lines.append('')

    for line in trailing_comments:
        result_lines.append(_prepend_hashmark(line))
    if trailing_comments:
        result_lines.append('')

    return '\n'.join(result_lines)


def ini_write_contents_to_file(filename: str, content: dict[str, HeadingInfo], trailing_comments: list[str]) -> None:
    text_content = ini_write_contents(content, trailing_comments)
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as fp:
        fp.write(text_content)
