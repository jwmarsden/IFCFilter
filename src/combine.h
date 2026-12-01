#pragma once

// Federation files of one zone, written as one: one project, one set of units and contexts, one site and one
// building, with levels of the same name as one level. Everything else is copied as it is, renumbered so the
// files don't clash; GUIDs are already unique across a run. What a dropped site, building or level placed is
// placed from what took its place instead, where it was, so nothing moves.

#include <filesystem>
#include <map>
#include <set>
#include <string>
#include <vector>

namespace ifcfilter {

struct CombineOptions {
    std::vector<std::string> inputs;  // federation files, and folders of them
    std::string out_dir;
    int name_part = 3;                 // which part of a file's name, split at '-', from 1, says what goes together: PRJ-ORG-Z01-... is Z01
    // A CSV that says, model by model, what each goes into, instead of going by name_part. If it isn't there, it's
    // written, listing every model with what it holds and nothing filled in, and nothing is combined. If it is,
    // models not in it yet are added, and each name in its combined column is written as one file.
    // For split runs, output_folder selects the discipline folder for the combined output; a blank keeps the default.
    std::string register_path;
};

// Returns a process exit code
int combine(const CombineOptions& options);

// A register's groups: each model, by its name, and the name of what it goes into. Models left blank aren't in it.
std::map<std::string, std::string> combine_groups(const std::string& register_path);
// Explicit output folder per combined group; blank entries use the original default.
std::map<std::string, std::string> combine_output_folders(const std::string& register_path);
// SKIP in the combined column: a model that split leaves out of the run altogether. Their stems, in lower case.
bool is_skip(std::string combined);
std::set<std::string> combine_skipped(const std::string& register_path);
// Says which of the register's models, of the disciplines given (in upper case), aren't among the models, and adds a
// row at its end for each model it hasn't got, with nothing in its combined column. Models are matched by file
// name, without .ifc, in any case, as split matches them. Returns how many were added.
size_t check_register(const std::string& register_path, const std::vector<std::filesystem::path>& models, const std::set<std::string>& disciplines);

// Writes federation files as one, at out_path. Returns false, having said why, if they can't be; summary says
// what it came to.
// corrected is each file's site IDs that corrections gave its elements: one of those that another file has too
// is joined to that file's element, as join-across-models does.
bool combine_files(const std::vector<std::filesystem::path>& paths, const std::filesystem::path& out_path, std::string& summary,
                   const std::map<std::filesystem::path, std::set<std::string>>& corrected = {});

}  // namespace ifcfilter
