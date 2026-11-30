from algorithm.altCA.gcle import GCLE
from context.table import Context
from util.util import Util
from algorithm.cca.cca_crisp import CCA
from algorithm.cbo.crisp_cbo import CBO

__author__ = 'Andrei'


def run_algorithms():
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
    utl = Util(ctx)

    # Initialize CBO
    cbo = CBO(utl)

    # Initial concept: all objects
    extent = cbo.obj
    intent = utl.up_arrow(extent)

    # Generate all formal concepts
    cbo.generate_from(extent, intent, 0)

    print('\n------- gcle ---------\n')

    c = Context("io/dav_11.csv")
    u = Util(c)

    cca = GCLE(c.context, u)
    cca.cca_gray_code()


def main():
    run_algorithms()

if __name__ == '__main__':
    main()
