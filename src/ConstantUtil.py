class ConstantModule(object):
    mongoIP = ''
    mongoUser = ''
    mongoPassword = ''
    redisIP=''
    redisPort=''
    redisPassword=''


    # 静态函数，加载配置文件
    @staticmethod
    def loadConfig():

        import os
        import sys
        dir = os.path.dirname(sys.argv[0])

        congfile = os.path.join(dir, 'config.txt')
        f = open(congfile)
        for lin in f:
            tmp = lin.strip('\n').split('=')
            if tmp[0] == 'mongo_ip':
                ConstantModule.mongoIP = tmp[1]
            elif tmp[0] == 'mongo_user':
                ConstantModule.mongoUser = tmp[1]
            elif tmp[0] == 'mongo_password':
                ConstantModule.mongoPassword = tmp[1]
            elif tmp[0] == 'redis_ip':
                ConstantModule.redisIP = tmp[1]
            elif tmp[0] == 'redis_port':
                ConstantModule.redisPort = tmp[1]
            elif tmp[0] == 'redis_password':
                ConstantModule.redisPassword = tmp[1]

        f.close()


if __name__ =='__main__':
    ConstantModule.loadConfig()
    print(ConstantModule.mongoIP)