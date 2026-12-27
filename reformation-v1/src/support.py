from objects import *
def plain():
    m=Model(34)
    for j in range(-12,13):
        m.brick('writing-surface',[0,j*.151,-.022],[4,.1496,.044],oak*m.r.uniform(.52,.83),OAK)
    m.brick('wall',[0,1.83,1],[4,.04,2],walnut,TAR)
    m.save('desk')
    for i in range(2):m.paper('proof',[1.1*i-.14,.192,.001],.28*X,-.384*Y,15+i)
    m.save('pages')
if __name__=='__main__':plain()
