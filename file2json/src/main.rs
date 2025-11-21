use regex::Regex;
use std::collections::HashMap;
use std::env::args; // get input args
use std::fs::read_to_string; // reading input
use std::io::Write;
use std::process::Command;
use std::sync::{Arc, Mutex};

lazy_static::lazy_static! {
    static ref DICT: Arc<Mutex<HashMap<String, String>>> = {
        if let Ok(dict) = std::fs::read_to_string(".target/dict.json") {
            Arc::new(Mutex::new(
            serde_json::from_str::<HashMap<String,String>>(&dict).unwrap()))
        } else {
            Default::default()
        }
    };
}

fn write_aligned_chunk(chunk: &[Vec<String>]) -> String {
    if chunk.is_empty() {
        return "\n".to_string();
    }

    // Calculate max width for each column
    let n_cols = chunk.iter().map(|r| r.len()).max().unwrap_or(0);
    let mut col_widths = vec![0; n_cols];

    for row in chunk {
        for (i, val) in row.iter().enumerate() {
            if val.len() > col_widths[i] {
                col_widths[i] = val.len();
            }
        }
    }

    let mut ret = String::new();

    // Write each row with padding
    for row in chunk {
        for (i, val) in row.iter().enumerate() {
            let width = col_widths[i];
            ret.push_str(&format!("{:width$} ", val, width = width));
        }
        ret.push_str("\n");
    }
    ret
}

fn skip_translate(words: &str) -> bool {
    let only_num = Regex::new(r"^[0-9.\-+_ €,/:]+$").unwrap();
    words.is_empty() || only_num.is_match(words)
}

fn translate(words: String) -> String {
    if skip_translate(&words) {
        return words;
    }

    {
        let dict = DICT.lock().unwrap();
        if let Some(ret) = dict.get(&words) {
            return ret.clone();
        }
    }

    let output = Command::new("trans")
        .arg("-brief")
        .arg("-no-auto")
        .arg("it:en")
        .arg(&words)
        .output()
        .expect("failed to execute process");

    let ret = String::from_utf8(output.stdout).expect("error failed to read translate value");
    let ret = ret.trim().to_string();
    println!("translate {words}: {ret}");

    DICT.lock().unwrap().insert(words.clone(), ret.clone());
    ret.to_string()
}

fn clean(words: &str) -> bool {
    let email_re = Regex::new(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}").unwrap();
    let link = Regex::new(r"[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}").unwrap();
    let has_thanks = words.contains("grazie");
    let has_tel = words.starts_with("tel");
    !email_re.is_match(words) && !link.is_match(words) && !has_tel && !has_thanks
}

fn replace_empty(v: Vec<String>) -> Vec<String> {
    if v.iter().find(|&s| !s.is_empty()).is_some() {
        v
    } else {
        vec![]
    }
}

fn main() {
    let inputs: Vec<String> = args().collect();
    if inputs.len() < 3 {
        println!("missing args");
        std::process::exit(1);
    }

    let text = read_to_string(&inputs[1]).expect("error: input file not found");
    let lines = text.lines();

    let re = Regex::new(r" {2,}").unwrap();
    let lines = lines
        .into_iter()
        .map(|line| {
            re.split(line)
                .map(|s| s.trim().to_string())
                .filter(|s| clean(&s))
                .map(translate)
                .collect::<Vec<String>>()
        })
        .map(replace_empty)
        .collect::<Vec<Vec<String>>>();

    let mut from = 0;
    let mut to = 0;
    let mut prev = 0;
    let mut out = String::new();
    for line in &lines {
        to += 1;
        if prev != line.len() {
            // when layout change
            prev = line.len();
            out.push_str(&write_aligned_chunk(&lines[from..to]));
            from = to;
            out.push_str("\n");
        }
    }

    let mut out_file = std::fs::File::create(&inputs[2]).expect("error: cannot open output file");
    out_file
        .write_all(out.as_bytes())
        .expect("error: failed to write output");

    if let Ok(mut out_dict) = std::fs::File::create(".target/dict.json") {
        let dict = DICT.lock().unwrap();
        let dict = serde_json::to_string_pretty(&*dict).unwrap();
        out_dict
            .write_all(dict.as_bytes())
            .expect("error: failed to write output");
    }
}
