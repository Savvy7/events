import cv2
import numpy as np

#Load the image in grayscale
image = cv2.imread('test.jpg', cv2.IMREAD_GRAYSCALE)

#Apply two Gaussian blurs with different sigmas
#Sigma 1 is the smaller blur, Sigma 2 is the larger blur
blur1 = cv2.GaussianBlur(image, (0, 0), sigmaX=1)
blur2 = cv2.GaussianBlur(image, (0, 0), sigmaX=3)

#Subtract the blurs to get the Difference of Gaussians
dog = blur1 - blur2

#Optional: Threshold to get clean black and white edges (1:44)
_, edges = cv2.threshold(dog, 10, 255, cv2.THRESH_BINARY)

cv2.imshow('DoG Edges', edges)
cv2.waitKey(0)
cv2.destroyAllWindows()