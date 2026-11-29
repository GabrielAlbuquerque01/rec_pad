from .pptxkit import *

def text(shape_list, x, y, w, h, value, size=1600, bold=False, color=TXT):
    shape_list.append(tbox(x, y, w, h, [para([run(value, sz=size, b=int(bold), color=color)],
                                          lnspc=110000)], anchor='ctr', ins=(0, 0, 0, 0)))


def cards(shape_list, items, columns=2):
    gap = 150000
    width = (MW - gap * (columns - 1)) // columns
    rows = (len(items) + columns - 1) // columns
    height = min(1450000, (3100000 - gap * (rows - 1)) // rows)
    for i, (title, lines) in enumerate(items):
        x = MX + (i % columns) * (width + gap)
        y = 1470000 + (i // columns) * (height + gap)
        shape_list.append(rect(x, y, width, height, LGRAY, LGRAY))
        text(shape_list, x+140000, y+80000, width-280000, 330000, title, 1550, True, NAVY)
        paras = [para([run(line, sz=1350, color=TXT)], bullet=True, marL=140000,
                       indent=-140000, lnspc=112000, spcbef=550) for line in lines]
        shape_list.append(tbox(x+140000, y+440000, width-280000, height-500000,
                               paras, anchor='t', ins=(0, 0, 0, 0)))

