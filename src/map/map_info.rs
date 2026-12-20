use super::style::{CSSClass, ROOM_COLORS, get_class_names, get_style};
use super::{RotationAngle, ViewBox, calc_point, decompress_base64_data};

use super::points::{Point, points_to_svg_path};
use ordermap::OrderSet;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use serde::{Deserialize, Deserializer};
use std::collections::HashMap;
use std::hash::Hash;
use svg::node::element::Group;

type MapInfoGenerateResult = Option<(Vec<Box<dyn svg::node::Node>>, ViewBox, OrderSet<CSSClass>)>;
type RoomOutlines = HashMap<i32, Vec<(f32, f32)>>;

#[derive(Debug, PartialEq)]
struct MapInfoTypeDataEntry {
    room_id: Option<i32>,
    points: Vec<Point>,
    close_path: bool,
}

#[derive(Debug, PartialEq, Hash, Eq, Clone, Copy)]
enum MapInfoType {
    Outline,
    Room,
    Unknown5, // Give it a better name if we know what it is
    BlockLine,
}

impl TryFrom<&str> for MapInfoType {
    type Error = &'static str;

    fn try_from(value: &str) -> Result<Self, Self::Error> {
        match value {
            // 0 means all entries
            "1" => Ok(MapInfoType::Outline),
            "2" => Ok(MapInfoType::Room),
            // 3, 4 are unknown
            "5" => Ok(MapInfoType::Unknown5),
            "6" => Ok(MapInfoType::BlockLine),
            _ => Err("Invalid map info type"),
        }
    }
}

#[derive(Debug)]
struct MapInfoTypeEntry(MapInfoType, Vec<MapInfoTypeDataEntry>);

#[derive(Debug)]
struct MapInfoLayer {
    map_info_type: MapInfoType,
    css: Vec<CSSClass>,
    force_connected: bool,
    colorize: bool,
}

impl<'de> Deserialize<'de> for MapInfoTypeEntry {
    fn deserialize<D>(deserializer: D) -> Result<Self, D::Error>
    where
        D: Deserializer<'de>,
    {
        let raw: Vec<String> = Vec::deserialize(deserializer)?;

        if let Some((first, rest)) = raw.split_first() {
            let map_info_type =
                MapInfoType::try_from(first.as_str()).map_err(serde::de::Error::custom)?;
            Ok(MapInfoTypeEntry(
                map_info_type,
                match map_info_type {
                    MapInfoType::Outline => process_map_info_outline_entries(rest),
                    MapInfoType::Room => process_map_info_room_entries(rest),
                    MapInfoType::BlockLine => process_map_info_room_entries(rest),
                    MapInfoType::Unknown5 => Vec::new(),
                },
            ))
        } else {
            Err(serde::de::Error::custom("Empty map info entry"))
        }
    }
}

#[pyclass]
pub(super) struct MapInfo {
    data: HashMap<MapInfoType, Vec<MapInfoTypeDataEntry>>,
}

impl MapInfo {
    pub(super) fn new() -> Self {
        MapInfo {
            data: HashMap::new(),
        }
    }

    pub(super) fn generate(&self, rotation: RotationAngle) -> MapInfoGenerateResult {
        let mut viewbox = None;
        let order = self.get_order();
        let mut svg_elements: Vec<Box<dyn svg::node::Node>> = Vec::with_capacity(order.len());
        let mut used_styles = OrderSet::new();

        for layer in order {
            if let Some(entries) = self.data.get(&layer.map_info_type) {
                if entries.is_empty() {
                    continue;
                }

                // Normalize and rotate points
                let entries: Vec<MapInfoTypeDataEntry> = entries
                    .iter()
                    .map(|entry| {
                        let points = entry
                            .points
                            .iter()
                            .map(|point| {
                                let mut p = calc_point(point.x, point.y, rotation);
                                p.connected = point.connected;
                                p
                            })
                            .collect();
                        MapInfoTypeDataEntry {
                            room_id: entry.room_id,
                            points,
                            close_path: entry.close_path,
                        }
                    })
                    .collect();

                let mut group = Group::new().set("class", get_class_names(&layer.css));
                for (index, entry) in entries.iter().enumerate() {
                    if let Some(path) =
                        points_to_svg_path(&entry.points, entry.close_path, layer.force_connected)
                    {
                        let path = if layer.colorize {
                            let color_class = ROOM_COLORS[index % ROOM_COLORS.len()];
                            used_styles.insert(color_class);
                            path.set("class", get_style(&color_class).class_name)
                        } else {
                            path
                        };
                        group = group.add(path);
                    }
                }
                svg_elements.push(Box::new(group));
                used_styles.extend(layer.css);
                if layer.map_info_type == MapInfoType::Outline {
                    viewbox = calc_viewbox(&entries);
                }
            }
        }

        Some((svg_elements, viewbox?, used_styles))
    }

    fn get_order(&self) -> Vec<MapInfoLayer> {
        if self.data.contains_key(&MapInfoType::BlockLine) {
            vec![
                MapInfoLayer {
                    map_info_type: MapInfoType::Room,
                    css: vec![],
                    force_connected: false,
                    colorize: true,
                },
                MapInfoLayer {
                    map_info_type: MapInfoType::Room,
                    css: vec![CSSClass::RoomUnreachable],
                    force_connected: false,
                    colorize: false,
                },
                MapInfoLayer {
                    map_info_type: MapInfoType::BlockLine,
                    css: vec![],
                    force_connected: false,
                    colorize: true,
                },
                MapInfoLayer {
                    map_info_type: MapInfoType::Outline,
                    css: vec![
                        CSSClass::FillNone,
                        CSSClass::OutlineStroke,
                        CSSClass::StrokeWidth2,
                    ],
                    force_connected: false,
                    colorize: false,
                },
            ]
        } else {
            vec![
                MapInfoLayer {
                    map_info_type: MapInfoType::Outline,
                    css: vec![CSSClass::RoomUnknown],
                    force_connected: true,
                    colorize: false,
                },
                MapInfoLayer {
                    map_info_type: MapInfoType::Room,
                    css: vec![CSSClass::OutlineStroke],
                    force_connected: false,
                    colorize: true,
                },
                MapInfoLayer {
                    map_info_type: MapInfoType::Outline,
                    css: vec![
                        CSSClass::FillNone,
                        CSSClass::OutlineStroke,
                        CSSClass::StrokeWidth2,
                    ],
                    force_connected: false,
                    colorize: false,
                },
            ]
        }
    }
}

#[pymethods]
impl MapInfo {
    #[pyo3(signature = (base64_data, reset = false))]
    fn set(&mut self, base64_data: String, reset: bool) -> PyResult<()> {
        let raw = decompress_base64_data(&base64_data)
            .map_err(|err| PyValueError::new_err(err.to_string()))?;
        let entries: Vec<MapInfoTypeEntry> = serde_json::from_slice(&raw)
            .map_err(|err| PyValueError::new_err(format!("Invalid map info: {err}")))?;
        if reset {
            self.data.clear();
        }
        entries.into_iter().for_each(|MapInfoTypeEntry(t, v)| {
            if !v.is_empty() {
                self.data.insert(t, v);
            }
        });
        Ok(())
    }

    /// Return room polygons in the original robot coordinate system.
    fn get_room_outlines(&self) -> RoomOutlines {
        self.data
            .get(&MapInfoType::Room)
            .into_iter()
            .flatten()
            .filter_map(|entry| {
                let room_id = entry.room_id?;
                if entry
                    .points
                    .iter()
                    .any(|p| !p.x.is_finite() || !p.y.is_finite())
                {
                    return None;
                }
                Some((room_id, entry.points.iter().map(|p| (p.x, p.y)).collect()))
            })
            .collect()
    }
}

fn process_map_info_outline_entries(data: &[String]) -> Vec<MapInfoTypeDataEntry> {
    // Pre-allocate with estimated capacity
    let filtered_count = data.iter().filter(|e| !e.is_empty()).count();
    let mut outlines = Vec::with_capacity(filtered_count);

    for entry in data.iter().filter(|e| !e.is_empty()) {
        let parts = entry.split(';').filter(|s| !s.is_empty()).skip(1); // skip the outline ID
        let mut path_points = Vec::new();

        for spec in parts {
            let mut coords = spec.splitn(3, ','); // coordinates are "x,y,type"
            if let (Some(x_str), Some(y_str)) = (coords.next(), coords.next())
                && let (Ok(x), Ok(y)) = (x_str.parse::<f32>(), y_str.parse::<f32>())
            {
                path_points.push(Point {
                    x,
                    y,
                    connected: coords.next().unwrap_or("1").trim() != "3-1-0",
                });
            }
        }

        // close the path back to the first point, if it should be connected
        // cannot use close_path here, because some outlines have multiple sub-paths (move commands)
        if let Some(first) = path_points.first().filter(|p| p.connected) {
            path_points.push(Point {
                x: first.x,
                y: first.y,
                connected: true,
            });
        }

        outlines.push(MapInfoTypeDataEntry {
            room_id: None,
            close_path: false,
            points: path_points,
        });
    }

    outlines
}

#[inline]
fn parse_coords(s: &str) -> Option<(f32, f32)> {
    let mut it = s.splitn(2, ',');
    let x = it.next()?.parse::<f32>().ok()?;
    let y = it.next()?.parse::<f32>().ok()?;
    Some((x, y))
}

fn process_map_info_room_entries(data: &[String]) -> Vec<MapInfoTypeDataEntry> {
    // Pre-allocate with estimated capacity
    let filtered_count = data.iter().filter(|e| !e.is_empty()).count();
    let mut rooms = Vec::with_capacity(filtered_count);

    for entry in data.iter().filter(|e| !e.is_empty()) {
        let mut parts = entry.split(';').filter(|s| !s.is_empty());
        let room_id = parts.next().and_then(|id| id.parse::<i32>().ok());
        let poly_points: Vec<Point> = parts
            .filter_map(parse_coords)
            .map(|(x, y)| Point {
                x,
                y,
                connected: true,
            })
            .collect();

        if poly_points.len() >= 3 {
            rooms.push(MapInfoTypeDataEntry {
                room_id,
                close_path: true,
                points: poly_points,
            });
        }
    }

    rooms
}

#[inline]
fn calc_viewbox(outlines: &[MapInfoTypeDataEntry]) -> Option<ViewBox> {
    let mut bounds = None;
    outlines
        .iter()
        .for_each(|e| minmax_points(e.points.iter(), &mut bounds));

    let (min_x_f, min_y_f, max_x_f, max_y_f) = bounds?;
    let (min_x, min_y) = (min_x_f.round() as i16, min_y_f.round() as i16);
    let (max_x, max_y) = (max_x_f.round() as i16, max_y_f.round() as i16);
    let (width, height) = ((max_x - min_x).max(1) as u16, (max_y - min_y).max(1) as u16);

    Some(ViewBox {
        min_x,
        min_y,
        max_x,
        max_y,
        width,
        height,
    })
}

#[inline]
fn minmax_points<'a, I: Iterator<Item = &'a Point>>(
    iter: I,
    bounds: &mut Option<(f32, f32, f32, f32)>,
) {
    for p in iter {
        match bounds {
            Some((min_x, min_y, max_x, max_y)) => {
                *min_x = min_x.min(p.x);
                *min_y = min_y.min(p.y);
                *max_x = max_x.max(p.x);
                *max_y = max_y.max(p.y);
            }
            None => *bounds = Some((p.x, p.y, p.x, p.y)),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use rstest::rstest;

    #[rstest]
    #[case("1", Ok(MapInfoType::Outline))]
    #[case("2", Ok(MapInfoType::Room))]
    #[case("5", Ok(MapInfoType::Unknown5))]
    #[case("6", Ok(MapInfoType::BlockLine))]
    #[case("invalid", Err("Invalid map info type"))]
    fn test_map_info_type_try_from(
        #[case] input: &str,
        #[case] expected: Result<MapInfoType, &str>,
    ) {
        assert_eq!(MapInfoType::try_from(input), expected);
    }

    #[test]
    fn test_deserialize_empty_entry() {
        let data = "[[],[\"1\"]]".as_bytes();
        let entries: serde_json::Result<Vec<MapInfoTypeEntry>> = serde_json::from_slice(data);
        assert!(entries.is_err());
        assert_eq!(
            entries.unwrap_err().to_string(),
            "Empty map info entry at line 1 column 4"
        );
    }

    #[test]
    fn test_get_room_outlines_uses_room_ids_and_unscaled_coordinates() {
        let entries = process_map_info_room_entries(&[
            "7;-100,50;200,50;200,-150;-100,-150".to_string(),
            "2;300,400;500,400;500,600".to_string(),
            "bad;0,0;100,0;100,100".to_string(),
            "9;0,0;100,100".to_string(),
        ]);
        let map_info = MapInfo {
            data: HashMap::from([
                (MapInfoType::Room, entries),
                (
                    MapInfoType::BlockLine,
                    process_map_info_room_entries(&["99;0,0;1,0;1,1".to_string()]),
                ),
            ]),
        };

        assert_eq!(
            map_info.get_room_outlines(),
            HashMap::from([
                (
                    7,
                    vec![
                        (-100.0, 50.0),
                        (200.0, 50.0),
                        (200.0, -150.0),
                        (-100.0, -150.0),
                    ],
                ),
                (2, vec![(300.0, 400.0), (500.0, 400.0), (500.0, 600.0)]),
            ]),
        );
    }

    #[test]
    fn test_get_room_outlines_empty() {
        assert!(MapInfo::new().get_room_outlines().is_empty());
    }

    #[test]
    fn test_generate_skips_empty_layers_and_entries_without_path() {
        let point = |x, y| Point {
            x,
            y,
            connected: true,
        };
        let map_info = MapInfo {
            data: HashMap::from([
                (MapInfoType::Room, Vec::new()),
                (
                    MapInfoType::Outline,
                    vec![
                        MapInfoTypeDataEntry {
                            room_id: None,
                            points: vec![point(0.0, 0.0)],
                            close_path: false,
                        },
                        MapInfoTypeDataEntry {
                            room_id: None,
                            points: vec![point(0.0, 0.0), point(5000.0, 5000.0)],
                            close_path: false,
                        },
                    ],
                ),
            ]),
        };

        let (elements, _, _) = map_info.generate(RotationAngle::Deg0).unwrap();

        // Empty room layer is skipped; both outline layers only contain the valid entry
        assert_eq!(elements.len(), 2);
        for element in elements {
            assert_eq!(element.to_string().matches("<path").count(), 1);
        }
    }
}
