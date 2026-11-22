
import unittest
from ..apclient import ini_helper
from logging import Logger


class MockLogger(Logger):
    def __init__(self):
        self.infos: list[str] = []
        self.warnings: list[str] = []
        self.errors: list[str] = []

    def info(self, msg: str, *args, **kwargs) -> None:
        self.infos.append(msg)
    def warning(self, msg: str, *args, **kwargs) -> None:
        self.warrnings.append(msg)
    def error(self, msg: str, *args, **kwargs) -> None:
        self.errors.append(msg)


class TestIniHelper(unittest.TestCase):
    def test_simple_case(self) -> None:
        test_data = """
        [heading]
        my_int = 5
        my_float = 3.0
        my_bool = false
        my_string = "hello"
        my_colour = "#ffaa22"

        # trailing comment
        """
        logger = MockLogger()
        result, trailing_comments = ini_helper.ini_read_file_contents("test.ini", test_data, logger)
        self.assertFalse(logger.errors)
        self.assertEqual(len(result), 1)
        self.assertIn('heading', result)
        fields = result['heading'].fields
        self.assertIn('my_int', fields)
        self.assertIn('my_float', fields)
        self.assertIn('my_bool', fields)
        self.assertIn('my_string', fields)
        self.assertIn('my_colour', fields)
        self.assertEqual(fields['my_int'].value, 5)
        self.assertEqual(fields['my_float'].value, 3.0)
        self.assertEqual(fields['my_bool'].value, False)
        self.assertEqual(fields['my_string'].value, "hello")
        self.assertEqual(fields['my_colour'].value, "#ffaa22")
        self.assertEqual(len(trailing_comments), 1)

    def test_multiple_headings(self) -> None:
        test_data = """
        [heading 1]  # line comment
        my_int = 5

        # separate heading
        [heading 2]
        my_int = 7
        """
        logger = MockLogger()
        result, trailing_comments = ini_helper.ini_read_file_contents("test.ini", test_data, logger)
        self.assertFalse(logger.errors)
        self.assertEqual(len(result), 2)
        self.assertIn('heading 1', result)
        self.assertIn('heading 2', result)
        self.assertIn('my_int', result['heading 1'].fields)
        self.assertIn('my_int', result['heading 2'].fields)
        self.assertEqual(result['heading 1'].fields['my_int'].value, 5)
        self.assertEqual(result['heading 2'].fields['my_int'].value, 7)
        self.assertIn('line comment', result['heading 1'].line_comment)
        self.assertIn('# separate heading', result['heading 2'].pre_comments)

    def test_string_escapes(self) -> None:
        test_data = r"""
        [heading]
        my_string = "a\n\""
        """
        logger = MockLogger()
        result, trailing_comments = ini_helper.ini_read_file_contents("test.ini", test_data, logger)
        self.assertFalse(logger.errors)
        self.assertEqual(result['heading'].fields['my_string'].value, "a\n\"")


    def test_invalid_missing_newlines(self) -> None:
        test_data = """
        [heading] my_int = 5
        # trailing comment
        """
        logger = MockLogger()
        result, trailing_comments = ini_helper.ini_read_file_contents("test.ini", test_data, logger)
        self.assertEqual(len(logger.errors), 1)
        self.assertIn("Unexpected identifier", logger.errors[0])
        self.assertEqual(len(result), 1)
        self.assertEqual(len(trailing_comments), 1)

    def test_invalid_missing_newline_around_headers(self) -> None:
        test_data = """
        [heading1][heading2]
        my_int = 5
        """
        logger = MockLogger()
        result, trailing_comments = ini_helper.ini_read_file_contents("test.ini", test_data, logger)
        self.assertEqual(len(logger.errors), 1)
        fields = result['heading1'].fields
        self.assertEqual(len(fields), 1)
        self.assertIn('my_int', fields)
        self.assertIn("Unexpected table heading", logger.errors[0])
        self.assertFalse(trailing_comments)

    def test_invalid_number_format(self) -> None:
        test_data = """
        [heading]
        my_int = 0xfg
        my_float = 1e+2
        my_invalid_float = 1e+-2
        """
        logger = MockLogger()
        result, trailing_comments = ini_helper.ini_read_file_contents("test.ini", test_data, logger)
        self.assertEqual(len(logger.errors), 2)
        self.assertIn('0xfg', logger.errors[0])
        self.assertIn('1e+-2', logger.errors[1])
        fields = result['heading'].fields
        self.assertEqual(len(fields), 1)
        self.assertIn('my_float', fields)
        self.assertEqual(fields['my_float'].value, 1e+2)

    def test_invalid_unclosed_string(self) -> None:
        test_data = """
        [heading]
        my_invalid_string = "asdf
        my_string = "test"
        """
        logger = MockLogger()
        result, trailing_comments = ini_helper.ini_read_file_contents("test.ini", test_data, logger)
        self.assertEqual(len(logger.errors), 2)
        fields = result['heading'].fields
        self.assertEqual(len(fields), 1)
        self.assertEqual(fields['my_string'].value, 'test')

    def test_invalid_assignment(self) -> None:
        test_data = """
        [heading]
        "string"
        invalid_assignment_1
        invalid_assignment_2 =
        =
        = 3
        """
        logger = MockLogger()
        result, trailing_comments = ini_helper.ini_read_file_contents("test.ini", test_data, logger)
        self.assertEqual(len(logger.errors), 5)
        self.assertIn('string', logger.errors[0])
        self.assertIn('expected an equal', logger.errors[1])
        self.assertIn('expected a value', logger.errors[2])
        self.assertIn('Unexpected token =', logger.errors[3])
        self.assertIn('Unexpected token =', logger.errors[4])
        # self.assertIn('expected a ', logger.errors[2])
        fields = {field.name: field for field in result['heading'].fields}
        self.assertEqual(len(fields), 0)

    def test_simple_writer(self) -> None:
        data = {
            "heading 1": ini_helper.HeadingInfo(" 1", {
                "my_int": ini_helper.FieldInfo(value=5),
                "my_string": ini_helper.FieldInfo(value="hello, world", pre_comments=["this is a string"]),
                "my_bool": ini_helper.FieldInfo(value=True, line_comment="This is a bool")
            },
            pre_comments=["comment 1", "# comment 2"])
        }
        result = ini_helper.ini_write_contents(data, ['trailing comment'])
        lines = [line for line in result.split('\n') if line]
        self.assertEqual(lines[0], "# comment 1")
        self.assertEqual(lines[1], "# comment 2")
        self.assertEqual(lines[2], "[heading 1]")
        self.assertEqual(lines[3], "my_int = 5")
        self.assertEqual(lines[4], '# this is a string')
        self.assertEqual(lines[5], 'my_string = "hello, world"')
        self.assertEqual(lines[6], 'my_bool = true  # This is a bool')

