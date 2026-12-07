#![forbid(unsafe_code)]

use std::collections::{BTreeMap, BTreeSet};

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':' in object".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(true));
    map.insert("result".to_string(), result);
    JsonValue::Object(map)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(false));
    map.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(map)
}

fn round_scale(x: f64, scale: f64) -> f64 {
    if !x.is_finite() || x == 0.0 {
        return 0.0;
    }
    let sign = if x < 0.0 { -1.0 } else { 1.0 };
    let val = (x.abs() * scale + 0.5).floor() / scale;
    let out = sign * val;
    if out == 0.0 { 0.0 } else { out }
}

struct ParsedProfile {
    total_samples: f64,
    self_map: BTreeMap<String, f64>,
    incl_map: BTreeMap<String, f64>,
    recursion_loops: BTreeSet<String>,
}

fn parse_folded_profile(text: &str) -> ParsedProfile {
    let mut total_samples = 0.0_f64;
    let mut self_map: BTreeMap<String, f64> = BTreeMap::new();
    let mut incl_map: BTreeMap<String, f64> = BTreeMap::new();
    let mut recursion_loops: BTreeSet<String> = BTreeSet::new();

    for raw_line in text.lines() {
        let trimmed = raw_line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        let Some((stack_part, count_part)) = trimmed.rsplit_once(char::is_whitespace) else {
            continue;
        };
        let Ok(count) = count_part.trim().parse::<f64>() else {
            continue;
        };
        if !count.is_finite() || count <= 0.0 {
            continue;
        }
        let frames: Vec<&str> = stack_part
            .split(';')
            .map(str::trim)
            .filter(|s| !s.is_empty())
            .collect();
        if frames.is_empty() {
            continue;
        }

        total_samples += count;
        if let Some(&leaf) = frames.last() {
            *self_map.entry(leaf.to_string()).or_insert(0.0) += count;
        }
        let mut seen: BTreeSet<&str> = BTreeSet::new();
        for &f in &frames {
            if !seen.insert(f) {
                recursion_loops.insert(f.to_string());
            }
        }
        for f in seen {
            *incl_map.entry(f.to_string()).or_insert(0.0) += count;
        }
    }

    ParsedProfile {
        total_samples,
        self_map,
        incl_map,
        recursion_loops,
    }
}

pub fn analyze_folded_stacks(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let text = payload
        .get("folded_text")
        .and_then(|v| v.as_str())
        .unwrap_or("");
    let target_arg = payload
        .get("target_func")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string();
    let opt_factor = payload
        .get("optimization_factor")
        .and_then(|v| v.as_f64())
        .unwrap_or(10.0)
        .max(1.0);
    let top_n = payload
        .get("top_n")
        .and_then(|v| v.as_i64())
        .unwrap_or(10)
        .max(1) as usize;

    let prof = parse_folded_profile(text);
    let mut rows: Vec<(f64, f64, String)> = prof
        .incl_map
        .iter()
        .map(|(fn_name, &incl)| {
            let self_s = *prof.self_map.get(fn_name).unwrap_or(&0.0);
            (self_s, incl, fn_name.clone())
        })
        .collect();

    rows.sort_by(|a, b| {
        b.0.partial_cmp(&a.0)
            .unwrap_or(std::cmp::Ordering::Equal)
            .then_with(|| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal))
            .then_with(|| a.2.cmp(&b.2))
    });

    let hot_paths: Vec<JsonValue> = rows
        .iter()
        .take(top_n)
        .map(|(self_s, incl, fn_name)| {
            let self_pct = if prof.total_samples > 0.0 {
                round_scale((*self_s / prof.total_samples) * 100.0, 100.0)
            } else {
                0.0
            };
            let incl_pct = if prof.total_samples > 0.0 {
                round_scale((*incl / prof.total_samples) * 100.0, 100.0)
            } else {
                0.0
            };
            let mut m = BTreeMap::new();
            m.insert("function".to_string(), JsonValue::Str(fn_name.clone()));
            m.insert(
                "self_samples".to_string(),
                JsonValue::Float(round_scale(*self_s, 10000.0)),
            );
            m.insert(
                "inclusive_samples".to_string(),
                JsonValue::Float(round_scale(*incl, 10000.0)),
            );
            m.insert("self_pct".to_string(), JsonValue::Float(self_pct));
            m.insert("inclusive_pct".to_string(), JsonValue::Float(incl_pct));
            JsonValue::Object(m)
        })
        .collect();

    let amdahl_target = if !target_arg.is_empty() {
        Some(target_arg)
    } else {
        rows.first().map(|r| r.2.clone())
    };
    let target_incl = amdahl_target
        .as_ref()
        .and_then(|t| prof.incl_map.get(t))
        .copied()
        .unwrap_or(0.0);
    let frac = if prof.total_samples > 0.0 {
        (target_incl / prof.total_samples).clamp(0.0, 1.0)
    } else {
        0.0
    };
    let max_speedup = if frac > 0.0 {
        round_scale(1.0 / ((1.0 - frac) + frac / opt_factor), 10000.0)
    } else {
        1.0
    };

    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(prof.total_samples > 0.0));
    out.insert(
        "total_samples".to_string(),
        JsonValue::Float(round_scale(prof.total_samples, 10000.0)),
    );
    out.insert(
        "unique_functions".to_string(),
        JsonValue::Int(prof.incl_map.len() as i64),
    );
    out.insert(
        "recursion_loops".to_string(),
        JsonValue::Array(
            prof.recursion_loops
                .into_iter()
                .map(JsonValue::Str)
                .collect(),
        ),
    );
    out.insert("hot_paths".to_string(), JsonValue::Array(hot_paths));
    out.insert(
        "amdahl_target".to_string(),
        amdahl_target.map(JsonValue::Str).unwrap_or(JsonValue::Null),
    );
    out.insert(
        "amdahl_fraction".to_string(),
        JsonValue::Float(round_scale(frac, 10000.0)),
    );
    out.insert(
        "optimization_factor".to_string(),
        JsonValue::Float(round_scale(opt_factor, 10000.0)),
    );
    out.insert(
        "amdahl_max_speedup".to_string(),
        JsonValue::Float(max_speedup),
    );
    JsonValue::Object(out)
}

pub fn diff_flamegraphs(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let base_text = payload
        .get("baseline_folded")
        .and_then(|v| v.as_str())
        .unwrap_or("");
    let curr_text = payload
        .get("current_folded")
        .and_then(|v| v.as_str())
        .unwrap_or("");
    let thresh = payload
        .get("regression_threshold_pct")
        .and_then(|v| v.as_f64())
        .unwrap_or(5.0)
        .max(0.0);

    let base = parse_folded_profile(base_text);
    let curr = parse_folded_profile(curr_text);

    let mut all_funcs: BTreeSet<String> = BTreeSet::new();
    for k in base.incl_map.keys() {
        all_funcs.insert(k.clone());
    }
    for k in curr.incl_map.keys() {
        all_funcs.insert(k.clone());
    }

    let mut regressions: Vec<(f64, String, f64, f64)> = Vec::new();
    let mut improvements: Vec<(f64, String, f64, f64)> = Vec::new();

    for fn_name in all_funcs {
        let b_s = *base.incl_map.get(&fn_name).unwrap_or(&0.0);
        let c_s = *curr.incl_map.get(&fn_name).unwrap_or(&0.0);
        let b_pct = if base.total_samples > 0.0 {
            (b_s / base.total_samples) * 100.0
        } else {
            0.0
        };
        let c_pct = if curr.total_samples > 0.0 {
            (c_s / curr.total_samples) * 100.0
        } else {
            0.0
        };
        let delta = round_scale(c_pct - b_pct, 100.0);
        if delta >= thresh {
            regressions.push((
                delta,
                fn_name,
                round_scale(b_pct, 100.0),
                round_scale(c_pct, 100.0),
            ));
        } else if delta <= -thresh {
            improvements.push((
                delta,
                fn_name,
                round_scale(b_pct, 100.0),
                round_scale(c_pct, 100.0),
            ));
        }
    }

    regressions.sort_by(|a, b| {
        b.0.partial_cmp(&a.0)
            .unwrap_or(std::cmp::Ordering::Equal)
            .then_with(|| a.1.cmp(&b.1))
    });
    improvements.sort_by(|a, b| {
        a.0.partial_cmp(&b.0)
            .unwrap_or(std::cmp::Ordering::Equal)
            .then_with(|| a.1.cmp(&b.1))
    });

    let to_json_list = |items: Vec<(f64, String, f64, f64)>| -> Vec<JsonValue> {
        items
            .into_iter()
            .map(|(delta, fn_name, b_pct, c_pct)| {
                let mut m = BTreeMap::new();
                m.insert("function".to_string(), JsonValue::Str(fn_name));
                m.insert("baseline_pct".to_string(), JsonValue::Float(b_pct));
                m.insert("current_pct".to_string(), JsonValue::Float(c_pct));
                m.insert("delta_pct".to_string(), JsonValue::Float(delta));
                JsonValue::Object(m)
            })
            .collect()
    };

    let reg_json = to_json_list(regressions);
    let imp_json = to_json_list(improvements);
    let ok = reg_json.is_empty();

    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(ok));
    out.insert(
        "baseline_total_samples".to_string(),
        JsonValue::Float(round_scale(base.total_samples, 10000.0)),
    );
    out.insert(
        "current_total_samples".to_string(),
        JsonValue::Float(round_scale(curr.total_samples, 10000.0)),
    );
    out.insert(
        "regression_threshold_pct".to_string(),
        JsonValue::Float(round_scale(thresh, 100.0)),
    );
    out.insert(
        "regression_count".to_string(),
        JsonValue::Int(reg_json.len() as i64),
    );
    out.insert(
        "improvement_count".to_string(),
        JsonValue::Int(imp_json.len() as i64),
    );
    out.insert("regressions".to_string(), JsonValue::Array(reg_json));
    out.insert("improvements".to_string(), JsonValue::Array(imp_json));
    JsonValue::Object(out)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing 'op' field");
    };
    let empty = BTreeMap::new();
    let payload = obj
        .get("payload")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);

    match op {
        "ping" => {
            let mut m = BTreeMap::new();
            m.insert("pong".to_string(), JsonValue::Bool(true));
            m.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            m.insert(
                "version".to_string(),
                JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()),
            );
            ok_response(JsonValue::Object(m))
        }
        "analyze_folded_stacks" => ok_response(analyze_folded_stacks(payload)),
        "diff_flamegraphs" => ok_response(diff_flamegraphs(payload)),
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_analyze_and_diff() {
        let raw = r#"{"op":"analyze_folded_stacks","payload":{"folded_text":"main;parse;parse 40\nmain;render 60\n","optimization_factor":10.0}}"#;
        let req = json::parse_json(raw).expect("valid json");
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("total_samples").unwrap().as_f64(), Some(100.0));
        assert_eq!(res.get("recursion_loops").unwrap().as_array().unwrap().len(), 1);
    }
}
