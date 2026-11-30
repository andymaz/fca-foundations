from util.context.table import Context


class Expand:
    def __init__(self, c: Context):
        self.context = c
        obj, values = self.expand()
        self.obj = obj
        self.attrib = c.attrib
        self.val = values

    def value2(self, r, v):
        rw = []
        for c in range(len(self.context.attrib)):
            if v > self.context.values[r][c]:
                rw.append(0)
            else:
                rw.append(1)
        return rw

    def value(self, r, v):
        return [0 if v > self.context.values[r][c] else 1 for c in range(len(self.context.attrib))]

    def row(self, r, obj):
        obj_result = []
        val_result = []
        bj = self.context.obj[r]
        for c in range(len(self.context.values[r])):
            if self.context.values[r][c] != 0:
                membership = self.context.values[r][c]
                if membership == 1.0:
                    temp = bj
                else:
                    temp = bj + '/' + str(self.context.values[r][c])
                if temp not in obj + obj_result:
                    obj_result.append(temp)
                    x = self.value(r, self.context.values[r][c])
                    val_result.append(x)
        return obj_result, val_result

    def expand(self):
        values = []
        obj = []
        for r in range(len(self.context.obj)):
            x, y = self.row(r, obj)
            obj.extend(x)
            values.extend(y)
        return obj, values

    def __str__(self):
        temp = f'{" ":>6}'
        for a in self.attrib:
            temp += f'{a:>5}'
        temp += '\n'
        i = 0
        for row in self.val:
            temp += f'{str(self.obj[i]):>6}'
            i += 1
            for c in row:
                temp += f'{c:>5}'
            temp += '\n'
        return temp

    def to_file(self, fn):
        with open(fn, 'w') as out_file:
            out_file.write(f'{""}')
            for a in self.attrib:
                out_file.write(f'{"," + a}')
            out_file.write('\n')
            i = 0
            for row in self.val:
                out_file.write(f'{str(self.obj[i])}')
                i += 1
                for c in row:
                    out_file.write(f'{"," + str(c)}')
                out_file.write('\n')

