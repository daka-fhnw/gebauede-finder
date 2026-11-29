import { getDistance } from "geolib";

export function calculateDistancesKm(list) {
  for (const entry of list) {
    const coordinate1 = entry.data?.coordinate;
    const coordinate2 = entry.result?.coordinate;
    if (coordinate1 && coordinate2) {
      const distanceKm = calculateDistanceKm(coordinate1, coordinate2);
      if (distanceKm !== null) {
        entry.result.coordinateDeviationKm = distanceKm;
      }
    }
  }
  return list;
}

function validCoordinate(coordinate) {
  return (
    Number.isFinite(coordinate.latitude) &&
    Number.isFinite(coordinate.longitude)
  );
}

function calculateDistanceKm(coordinate1, coordinate2) {
  if (validCoordinate(coordinate1) && validCoordinate(coordinate2)) {
    return getDistance(coordinate1, coordinate2, 10) / 1000;
  }
  return null;
}
