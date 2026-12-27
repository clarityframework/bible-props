// Return the first triangle hit by each sight line in unmodified, decoded world coordinates.
#include <cmath>
#include <embree4/rtcore.h>
extern "C" int hits(float *v, int nv, int *f, int nf, float *orig, float *dest, int count, int *out,
                    float *depth) {
  static auto dev = rtcNewDevice("threads=2");
  if (!dev)
    return 1;
  auto scene = rtcNewScene(dev);
  auto g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, v, 0, 3 * sizeof(float),
                             nv);
  rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, f, 0, 3 * sizeof(int),
                             nf);
  rtcCommitGeometry(g);
  rtcAttachGeometry(scene, g);
  rtcReleaseGeometry(g);
  rtcCommitScene(scene);
  for (int j = 0; j < count; j++, orig += 3, dest += 3) {
    RTCRayHit h{};
    h.ray.org_x = orig[0];
    h.ray.org_y = orig[1];
    h.ray.org_z = orig[2];
    h.ray.dir_x = dest[0] - orig[0];
    h.ray.dir_y = dest[1] - orig[1];
    h.ray.dir_z = dest[2] - orig[2];
    h.ray.tnear = .00001f;
    h.ray.tfar = 1.001f;
    h.ray.mask = 1;
    h.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &h);
    out[j] = h.hit.geomID == RTC_INVALID_GEOMETRY_ID ? -1 : int(h.hit.primID);
    depth[j] = h.ray.tfar;
  }
  rtcReleaseScene(scene);
  return rtcGetDeviceError(dev) != RTC_ERROR_NONE;
}
