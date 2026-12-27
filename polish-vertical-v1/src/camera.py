import numpy as np
from numpy import cos, sin

V = np.array


def camera(target, yaw, pitch, distance, height, center, size):
    a, b = np.deg2rad([yaw, pitch])
    fw = V([-sin(a) * cos(b), cos(a) * cos(b), -sin(b)])
    r = V([cos(a), sin(a), 0.0])
    lens = size[1] * distance / height
    return V([target - fw * distance, r, np.cross(r, fw), fw, [lens, *np.multiply(size, center)]], "f")


def project(points, cam, size):
    q = (points - cam[0]) @ cam[1:4].T
    if np.min(q[:, 2]) < 0.02:
        raise ValueError("Camera intersects subject")
    return (q[:, :2] / q[:, 2:] * [1, -1] * cam[4, 0] + cam[4, 1:]) / size


def rect(x):
    return np.r_[x.min(0), x.max(0)]
