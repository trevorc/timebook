import csv
import sqlite3
import sys
import unittest
from StringIO import StringIO

from timebook.commands import format_csv


class WindowsOutput(StringIO):
    def write(self, data):
        StringIO.write(self, data.replace('\n', '\r\n'))


class CSVTest(unittest.TestCase):
    def test_redirected_output(self):
        conn = sqlite3.connect(':memory:')
        db = conn.cursor()
        db.execute('create table entry(sheet, start_time, end_time, description)')
        db.execute("insert into entry values ('demo', 1000, 4600, 'a, b')")
        for platform, output in [('win32', WindowsOutput()), ('linux2', StringIO())]:
            stdout, original = sys.stdout, sys.platform
            try:
                sys.stdout, sys.platform = output, platform
                format_csv(db, 'demo', '')
            finally:
                sys.stdout, sys.platform = stdout, original
            data = output.getvalue()
            self.assertEqual(data.count('\r\n'), 3)
            self.assertNotIn('\r\r\n', data)
            rows = list(csv.reader(StringIO(data)))
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[1][2:], ['3600', 'a, b'])
            self.assertEqual(rows[2][2], '=SUM(C2:C2)/3600')
        conn.close()


if __name__ == '__main__':
    unittest.main()
