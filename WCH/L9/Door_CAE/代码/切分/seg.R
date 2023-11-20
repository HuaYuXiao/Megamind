# Install and load required libraries
install.packages(c("tidyverse", "zoo"))
library(tidyverse)
library(zoo)

# Set options
options(warn=-1)

# Define parameters
building <- 'WCH'
lift <- 'L2'
cpnt <- 'Door'
modelType <- 'CAE'
pklName <- ifelse(cpnt == 'Door', paste(building, lift, "Door", sep="_"), paste(building, lift, "Car", sep="_"))
modelName <- paste(building, lift, cpnt, sep="_")
rootPath <- sprintf("E:/%s/%s", building, lift)
prjPath <- sprintf("%s/%s_%s", rootPath, cpnt, modelType)

monthsTrain <- c('202304', '202305', '202306')
monthsTest <- c('202301', '202302', '202303')
months <- c(monthsTrain, monthsTest)

dataPath <- sprintf("%s/数据", prjPath)
signalPath <- sprintf("%s/信号", dataPath)
indexPath <- sprintf("%s/序号", dataPath)
modelPath <- sprintf("%s/模型", prjPath)
resultPath <- sprintf("%s/结果", prjPath)
scatterPath <- sprintf("%s/散点图", resultPath)
KDEPath <- sprintf("%s/KDE图", resultPath)
watchPath <- sprintf("%s/观测", prjPath)
codePath <- sprintf("%s/代码", prjPath)
resultName <- sprintf("异常样本_%s.xlsx", modelName)

inputSize <- 120
validLen <- 80

# Set hyperparameters
kernelSize <- 8
stride <- 3
padding <- 3

batchSize <- 512
channelBig <- 512
channelMid <- 256
channelTiny <- 128

epoch <- 100
lr <- 0.001
magnification <- 10
thresAbnormal <- 3.25

colorLeft <- 'tab:blue'
colorRight <- 'tab:red'

# Save the list and create the output folder if it doesn't exist
chdir <- function(path) {
  if (!dir.exists(path)) {
    dir.create(path, recursive = TRUE)
  }
  setwd(path)
}

# Define preprocess function
preprocess <- function(df) {
  # Implement preprocessing logic
}

# Define segDoor function
segDoor <- function(df) {
  doorList <- list()
  df$doorFlag <- (sign(df$Door - 0.01) + sign(0.1 - df$Brake)) / 2
  
  doorseg_group <- split(df, cumsum(df$doorFlag != 1))
  for (key in names(doorseg_group)) {
    v <- doorseg_group[[key]]
    if (nrow(v) > validLen) {
      v <- v[, !names(v) %in% c("doorFlag")]
      doorList[[length(doorList) + 1]] <- v
    }
  }
  
  return(doorList)
}

# Define segCar function
segCar <- function(df) {
  carList <- list()
  df$carFlag <- sign(df$Brake - 0.3)
  
  carseg_group <- split(df, cumsum(df$carFlag == 1))
  for (key in names(carseg_group)) {
    v <- carseg_group[[key]]
    if (nrow(v) > 100) {
      v <- v[, !names(v) %in% c("doorFlag")]
      v$Motor <- rollmean(v$Motor, k = 10, align = "right")
      v$Motor <- rollmean(v$Motor, k = 5, align = "right")
      carList[[length(carList) + 1]] <- v
    }
  }
  
  return(carList)
}

# Define main function
main <- function(month) {
  inputDirectory <- sprintf("%s/%s/%s/rawcsv", rootPath, building, lift, month)
  outputDirectory <- sprintf("%s/%s/%s/pickle", rootPath, building, lift, month)
  
  carListAll <- list()
  doorListAll <- list()
  
  setwd(inputDirectory)
  files <- list.files(pattern = "*.csv", full.names = TRUE)
  for (file_name in files) {
    df <- read.csv(file_name, stringsAsFactors = FALSE)
    df <- preprocess(df)
    
    doorList <- segDoor(df)
    doorListAll <- append(doorListAll, doorList)
    
    carList <- segCar(df)
    carListAll <- append(carListAll, carList)
  }
  
  lenDoor <- length(doorListAll)
  lenCar <- length(carListAll)
  cat(sprintf("门样本数=%d，车样本数=%d\n", lenDoor, lenCar))
  
  if (lenDoor > lenCar * 2.5 || lenDoor > lenCar * 2.5) {
    cat("门车样本数失衡，请重新检查\n")
  }
  if (lenDoor < 1000 || lenDoor < 1000) {
    cat("门车样本数过少，请重新检查\n")
  }
  
  setwd(outputDirectory)
  if (length(list.files(outputDirectory)) > 0) {
    cat("文件夹非空，将覆盖原文件\n")
  }
  
  saveRDS(doorListAll, sprintf("%s_%s_Door_%s.rds", building, lift, month))
  saveRDS(carListAll, sprintf("%s_%s_Car_%s.rds", building, lift, month))
}

# Execute main function
for (month in monthsTest) {
  cat("处理中：", building, lift, month, "\n")
  main(month)
}
