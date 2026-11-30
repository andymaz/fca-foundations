from context.table import Context
from util.util import Util
from algorithm.cca.cca_crisp import CCA
from algorithm.cbo.crisp_cbo import CBO

__author__ = 'Andrei'


def create_report():
    dr = 'io/'
    name = 'dav_11.csv'

    c = Context(dr + name)
    print(c)
    u = Util(c)
    print('\ncalculated using cca algorithm\n')
    cca = CCA(c.context, u)
    cca.cca()
    print('\ncalculated using cbo algorithm\n')


    ctx = Context("io/dav_11.csv")
    util = Util(ctx)

    # Initialize CBO
    cbo = CBO(util)

    # Initial concept: all objects
    extent = cbo.obj
    intent = util.up_arrow(extent)

    # Generate all formal concepts
    cbo.generate_from(extent, intent, 0)

def main():
    create_report()

if __name__ == '__main__':
    main()
